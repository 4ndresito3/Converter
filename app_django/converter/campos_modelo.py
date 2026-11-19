"""Related fields exposed by model lists and their filtering API."""

from django.core.exceptions import FieldDoesNotExist
from django.db.models import Case, CharField, F, Value, When


def tiene_provincia_identificador(modelo):
    from .models import Identificador

    try:
        campo = modelo._meta.get_field("identificador")
    except FieldDoesNotExist:
        return False
    return campo.concrete and campo.many_to_one and campo.related_model is Identificador


def incluir_provincia(queryset):
    from .models import Provincias

    if not tiene_provincia_identificador(queryset.model):
        return queryset
    return queryset.annotate(provincia=Case(
        *[When(identificador__provincia=codigo, then=Value(nombre)) for codigo, nombre in Provincias.choices],
        default=F("identificador__provincia"),
        output_field=CharField(),
    ))
