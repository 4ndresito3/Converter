from django.apps import apps
from django.db import models


# Usa el "label" de tu aplicación Django.
APP_LABEL = "converter"

# Modelos auxiliares que no representan datos para analizar.
MODELOS_EXCLUIDOS = {
    "identificador",
    "logs",
    "watchfolder",
}

CAMPOS_EXCLUIDOS = {

}

# Excepciones compartidas por todos los modelos.
CAMPOS_ANIO = {"anio"}

TIPOS_NUMERICOS = (
    models.IntegerField,
    models.FloatField,
    models.DecimalField,
)


def describir_campo(campo):
    """Devuelve metadatos para gráficos o None si no se admite."""

    if (
        not campo.concrete
        or campo.is_relation
        or campo.primary_key
        or campo.auto_created
        or campo.name in CAMPOS_EXCLUIDOS
    ):
        return None

    resultado = {
        "etiqueta": str(campo.verbose_name),
        "ordenado": False,
    }

    # El año es una agrupación ordenada, aunque sea IntegerField.
    if campo.name in CAMPOS_ANIO:
        resultado.update(tipo="grupo", ordenado=True)

    # Los códigos con choices son categorías, no medidas.
    elif campo.choices:
        resultado["tipo"] = "grupo"

    elif isinstance(campo, models.BooleanField):
        resultado["tipo"] = "grupo"

    elif isinstance(campo, (models.DateField, models.DateTimeField)):
        resultado.update(tipo="grupo", ordenado=True)

    elif isinstance(campo, TIPOS_NUMERICOS):
        resultado["tipo"] = "numero"

    elif isinstance(campo, models.CharField):
        resultado["tipo"] = "grupo"

    else:
        # Por ejemplo: JSON, archivos o textos largos.
        return None

    return resultado


def obtener_catalogo_graficos():
    catalogo = {}

    app = apps.get_app_config(APP_LABEL)

    for modelo in app.get_models():
        nombre = modelo._meta.model_name

        if (
            nombre in MODELOS_EXCLUIDOS
            or modelo._meta.proxy
            or modelo._meta.abstract
        ):
            continue

        campos = {}

        for campo in modelo._meta.get_fields():
            descripcion = describir_campo(campo)

            if descripcion is not None:
                campos[campo.name] = descripcion

        # Solo incluimos modelos que tengan alguna medida numérica.
        if not any(
            info["tipo"] == "numero"
            for info in campos.values()
        ):
            continue

        catalogo[nombre] = {
            "modelo": modelo,
            "etiqueta": str(modelo._meta.verbose_name),
            "campos": campos,
        }

    return catalogo