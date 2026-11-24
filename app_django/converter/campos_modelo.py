"""Related fields exposed by model lists and their filtering API."""

from django.core.exceptions import FieldDoesNotExist
from django.db import models
from django.db.models import Case, CharField, F, Q, Value, When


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


def campos_filtro_listado(modelo, columnas=(), *, seleccionados=True):
    campos = {
        campo.name: {"filtrar": seleccionados, "modo": "", "tipo": campo.get_internal_type(), "valor": ""}
        for campo in modelo._meta.concrete_fields
    }
    orden = list(dict.fromkeys([*columnas, *campos]))
    if tiene_provincia_identificador(modelo):
        from .models import Provincias

        campos["provincia"] = {
            "filtrar": seleccionados, "modo": "Todo", "tipo": "CharField", "valor": [],
            "opciones": list(Provincias.labels),
        }
        if "provincia" in orden:
            orden.remove("provincia")
        orden.insert(orden.index("identificador") + 1, "provincia")
    return {nombre: campos[nombre] for nombre in orden if nombre in campos}

def valor_para_calculo(queryset, atributo):
    from .functions import get_valor_default

    campo = queryset.query.resolve_ref(atributo).output_field
    presente = Q(**{f"{atributo}__isnull": False})
    if isinstance(campo, (models.BooleanField, models.DateField)):
        return presente
    return presente & ~Q(**{atributo: get_valor_default(type(campo))})
