"""JSON endpoints for the dictionary editor; presentation lives in static JS/CSS."""

import json

from django.contrib.admin import site
from django.db import transaction
from django.http import JsonResponse
from django.middleware.csrf import get_token
from django.urls import reverse
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.http import require_GET, require_http_methods

from .dictionary_forms import DictionaryEditorForm, validate_dictionary_values
from .csv_reprocessing import reactivate_pending_csvs
from .models import Diccionarios


def editor_admin(request):
    model_admin = site._registry[Diccionarios]
    if not site.has_permission(request) or not model_admin.has_view_or_change_permission(request):
        return None
    return model_admin


def pending_aliases(dictionary):
    """Group repeated CSV headers, retaining the files where they were detected."""
    pending = dictionary.claves_faltantes or {}
    # Older rows may contain a plain list instead of a mapping of filenames.
    groups = pending if isinstance(pending, dict) else {"": pending}
    aliases = {}
    for filename, values in groups.items():
        if not isinstance(values, list) or any(not isinstance(alias, str) for alias in values):
            raise ValueError("El formato de los alias pendientes no es válido.")
        for alias in values:
            files = aliases.setdefault(alias, [])
            if filename and filename not in files:
                files.append(filename)
    return aliases


def compatible_fields(fields):
    return isinstance(fields, dict) and all(
        isinstance(values, list) and all(isinstance(value, str) for value in values)
        for values in fields.values()
    )


@never_cache
@require_GET
def dictionary_catalog(request):
    model_admin = editor_admin(request)
    if model_admin is None:
        return JsonResponse({"error": "No tienes permiso para consultar los diccionarios."}, status=403)
    dictionaries = []
    for item in model_admin.get_queryset(request).order_by("modelo"):
        if not model_admin.has_view_or_change_permission(request, item):
            continue
        try:
            pending = pending_aliases(item)
        except ValueError as error:
            return JsonResponse({"error": str(error)}, status=409)
        dictionaries.append({
            "id": item.pk, "modelo": item.modelo,
            "url": reverse("converter:dictionary_detail", args=[item.pk]),
            "puede_editar": model_admin.has_change_permission(request, item),
            "atributos": list(item.campos) if compatible_fields(item.campos) else [],
            "pendientes": [
                {"alias": alias, "archivos": files}
                for alias, files in pending.items()
            ],
        })
    return JsonResponse({
        "diccionarios": dictionaries,
        "csrf_token": get_token(request),
    })


@transaction.non_atomic_requests
@never_cache
@require_http_methods(["POST"])
@csrf_protect
def dictionary_assign_aliases(request):
    model_admin = editor_admin(request)
    if model_admin is None:
        return JsonResponse({"error": "No tienes permiso para asignar alias."}, status=403)
    if request.content_type != "application/json":
        return JsonResponse({"error": "Envía el contenido como application/json."}, status=415)
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except (ValueError, UnicodeDecodeError, RecursionError):
        return JsonResponse({"error": "Introduce un JSON válido."}, status=400)
    assignments = payload.get("asignaciones") if isinstance(payload, dict) else None
    if not isinstance(assignments, dict) or any(
        not isinstance(mapping, dict) or any(not isinstance(key, str) for key in mapping.values())
        for mapping in assignments.values()
    ):
        return JsonResponse({"error": "Envía las asignaciones de cada diccionario."}, status=400)

    with transaction.atomic():
        # Lock in a stable order and validate the complete batch before writing.
        pending = {}
        for item in model_admin.get_queryset(request).select_for_update().order_by("pk"):
            if not model_admin.has_view_or_change_permission(request, item):
                continue
            try:
                aliases = pending_aliases(item)
            except ValueError as error:
                return JsonResponse({"error": str(error)}, status=409)
            if aliases:
                pending[str(item.pk)] = (item, aliases)
        if assignments.keys() != pending.keys():
            return JsonResponse({"error": "Los pendientes han cambiado. Actualiza la lista antes de guardar."}, status=409)
        updates = []
        for pk, (item, aliases) in pending.items():
            if not model_admin.has_change_permission(request, item):
                return JsonResponse({"error": "No tienes permiso para modificar " + item.modelo + "."}, status=403)
            mapping = assignments[pk]
            if mapping.keys() != aliases.keys():
                return JsonResponse({"error": "Debes asignar todos los alias actuales. Actualiza la lista si ha cambiado."}, status=409)
            if not compatible_fields(item.campos):
                return JsonResponse({"error": "El diccionario no tiene un formato compatible."}, status=409)
            fields = {key: list(values) for key, values in item.campos.items()}
            for alias, key in mapping.items():
                if key not in fields:
                    return JsonResponse({"error": "Selecciona un atributo válido para cada alias."}, status=400)
                if any(alias in values for other, values in fields.items() if other != key):
                    return JsonResponse({"error": "El alias «" + alias + "» ya pertenece a otro atributo de " + item.modelo + "."}, status=409)
                if alias not in fields[key]:
                    fields[key].append(alias)
            updates.append((item, fields))
        for item, fields in updates:
            item.campos = fields
            item.save(update_fields=["campos"])

    # The aliases must be committed before the watcher can pick up any CSV.
    # Retain pending filenames until renaming succeeds, allowing safe retries.
    errors = []
    for original, _ in updates:
        with transaction.atomic():
            item = Diccionarios.objects.select_for_update().get(pk=original.pk)
            if item.claves_faltantes != original.claves_faltantes or item.campos != original.campos:
                errors.append("Los pendientes han cambiado. Actualiza la lista antes de reintentar.")
                continue
            item.claves_faltantes, file_errors = reactivate_pending_csvs(item.claves_faltantes)
            errors.extend(file_errors)
            item.save(update_fields=["claves_faltantes"])
    if errors:
        return JsonResponse({
            "guardado": True,
            "error": "Los alias se han guardado, pero quedan CSV sin reactivar. " + " ".join(errors),
        }, status=409)
    return JsonResponse({"guardado": True})


@never_cache
@require_http_methods(["GET", "PUT"])
@csrf_protect
def dictionary_detail(request, pk):
    model_admin = editor_admin(request)
    if model_admin is None:
        return JsonResponse({"error": "No tienes permiso para consultar los diccionarios."}, status=403)
    try:
        dictionary = model_admin.get_queryset(request).get(pk=pk)
    except (Diccionarios.DoesNotExist, OverflowError):
        return JsonResponse({"error": "El diccionario no existe."}, status=404)
    if not model_admin.has_view_or_change_permission(request, dictionary):
        return JsonResponse({"error": "No tienes permiso para consultar este diccionario."}, status=403)
    can_edit = model_admin.has_change_permission(request, dictionary)
    if request.method == "PUT":
        if not can_edit:
            return JsonResponse({"error": "Sólo tienes permiso de lectura."}, status=403)
        if request.content_type != "application/json":
            return JsonResponse({"error": "Envía el contenido como application/json."}, status=415)
        try:
            raw = request.body.decode("utf-8")
        except UnicodeDecodeError:
            return JsonResponse({"error": "El JSON debe estar codificado en UTF-8."}, status=400)
        form = DictionaryEditorForm({"campos": raw})
        if not form.is_valid():
            return JsonResponse({"error": " ".join(form.errors["campos"])}, status=400)
        with transaction.atomic():
            # Validate against the current row, including changes made since loading the page.
            try:
                dictionary = model_admin.get_queryset(request).select_for_update().get(pk=pk)
            except Diccionarios.DoesNotExist:
                return JsonResponse({"error": "El diccionario ya no existe."}, status=404)
            current = dictionary.campos
            if not isinstance(current, dict) or any(
                not isinstance(values, list) or any(not isinstance(value, str) for value in values)
                for values in current.values()
            ):
                return JsonResponse({"error": "El diccionario no tiene un formato compatible con este editor."}, status=409)
            errors = validate_dictionary_values(current, form.cleaned_data["campos"])
            if errors:
                return JsonResponse({"errors": errors}, status=400)
            dictionary.campos = form.cleaned_data["campos"]
            dictionary.save(update_fields=["campos"])
    return JsonResponse({
        "id": dictionary.pk,
        "modelo": dictionary.modelo,
        "campos": dictionary.campos,
        "puede_editar": can_edit,
    })
