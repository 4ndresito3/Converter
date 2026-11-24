from .models import *
from django.apps import apps
from django.db import transaction
from django.http import JsonResponse
import pandas as pd


# FUNCTIONS GO HERE #
def loggear(tipo, mensaje):
    from .models import Log
    Log.objects.create(tipo=tipo, mensaje=mensaje)

def csv_detection(file_name):
    ## Sección obtención tipo y año csvs de 2016-2019 (los anteriores a 2016 son .SAV así que no se pueden cargar)
    try: 
        normalized_type = file_name.split("nac")
        type_pre_2020 = normalized_type[0].upper()
        year_pre_2020 = int(normalized_type[-1].split(".")[0])
        return csv_detect_model(type_pre_2020), year_pre_2020
    except ValueError:
        ## Sección obtención tipo y año csvs 2020-present 
        ## falta revisar los archivos que tiene nombres raros con cosas del COVID y eso
        normalized_type = file_name.split("_")
        type = normalized_type[1][:-3].upper()
        year = int(normalized_type[-1].split(".")[0])
        return csv_detect_model(type), year

def csv_detect_model(type):
    for model in apps.get_app_config('converter').get_models():
        model_type = "".join(filter(str.isupper,model.__name__))
        
        if type == "CT" and model.__name__ == "CultivoTransitorio":
            return model
        if type == "EU" and model.__name__ == "Empleo":
            return model
        if type == "GV" and model.__name__ == "GanadoOvino":
            return model
        if type == "GL" and model.__name__ == "GanadoVacuno":
            return model
        if type == "VM" and model.__name__ == "MovimientoGanado":
            return model
        if type == "SU" and model.__name__ == "UsoSuelo":
            return model
        if type == "VGL" and model.__name__ == "VentaGanadoVacuno":
            return model
        if type == model_type and model.__name__ != "Empleo" and model.__name__ != "GanadoOvino":
            return model

def parsear_csv(file_csv):
    import pandas as pd
    try:
        data_frame = pd.read_csv(file_csv, sep=';', decimal=',', na_values=[' ', '']).fillna(0)
    except UnicodeDecodeError:
        data_frame = pd.read_csv(file_csv, sep=';', decimal=',', na_values=[' ', ''], encoding="latin1").fillna(0)
    loggear("INFO", f"{file_csv.stem} - Primera columna: {repr(data_frame.columns[0])}")
    return data_frame

def crear_mapa_alias(modelo):
    mapa = {}

    for campo_modelo, alias in modelo.get_lista_alias().items():
        for nombre in alias:

            if nombre in mapa:
                loggear("ERROR",f"Campo repetido: {nombre} en {str(modelo)}")

            mapa[nombre] = campo_modelo

    return mapa

def normalizar_dataframe(dataframe,mapa_alias):
    dataframe = dataframe.copy()

    columnas_renombradas = {
        columna: mapa_alias[columna]
        for columna in dataframe.columns
        if columna in mapa_alias
    }

    return dataframe.rename(columns=columnas_renombradas)

def obtener_campos_importables(modelo):
    return {
        campo.name
        for campo in modelo._meta.concrete_fields
        if not campo.primary_key
        and campo.name != "Identificador" and campo.name != "anyo"
    }

def convertir_booleano_encuesta(valor):
    if pd.isna(valor) or (isinstance(valor, str) and not valor.strip()):
        return False

    if isinstance(valor, bool):
        return valor

    valor = str(valor).strip()

    if valor in {"1", "1.0"}:
        return True

    if valor in {"SI","SÍ","si","sí"}:
        return True

    if valor in {"2", "2.0"}:
        return False

    if valor in {"NO","no","No"}:
        return False
    
    # Por ejemplo, los valores vacíos convertidos previamente a 0
    if valor in {"", "0", "0.0"}:
        return False

    raise ValueError(
        f"Valor booleano de encuesta no válido: {valor}"
    )

def crear_identificadores_en_lote(codigos):
    from .models import (
        Canton, Estrato, Segmento, Parroquia,
        Provincias, Identificador,
    )
    # Identificadores que ya existen
    identificadores = Identificador.objects.in_bulk(
        codigos,
        field_name="codigo",
    )

    codigos_faltantes = set(codigos) - identificadores.keys()

    if not codigos_faltantes:
        return identificadores

    # Cargamos las tablas auxiliares una sola vez
    cantones = {
        (canton.provincia, canton.codigo): canton
        for canton in Canton.objects.all()
    }

    estratos = {
        estrato.codigo: estrato
        for estrato in Estrato.objects.all()
    }

    segmentos = {
        (segmento.estrato_id, segmento.codigo): segmento
        for segmento in Segmento.objects.all()
    }

    parroquias = {
        (parroquia.canton_id, parroquia.codigo): parroquia
        for parroquia in Parroquia.objects.all()
    }

    nuevos_identificadores = []

    for codigo in codigos_faltantes:
        provincia_codigo = codigo[:2]

        provincia = (
            provincia_codigo
            if provincia_codigo in Provincias.values
            else Provincias.ZONAS_NO_DELIMITADAS
        )

        codigo_canton = codigo[2:4]
        codigo_parroquia = codigo[4:6]
        codigo_estrato = codigo[6:8]
        codigo_segmento = codigo[8:13]
        numero_cuestionario = codigo[13:]

        # Cantón
        clave_canton = (provincia, codigo_canton)
        canton = cantones.get(clave_canton)

        if canton is None:
            canton = Canton.objects.create(
                codigo=codigo_canton,
                provincia=provincia,
            )
            cantones[clave_canton] = canton

        # Estrato
        estrato = estratos.get(codigo_estrato)

        if estrato is None:
            estrato = Estrato.objects.create(
                codigo=codigo_estrato,
                descripcion="",
            )
            estratos[codigo_estrato] = estrato

        # Segmento
        clave_segmento = (estrato.pk, codigo_segmento)
        segmento = segmentos.get(clave_segmento)

        if segmento is None:
            segmento = Segmento.objects.create(
                codigo=codigo_segmento,
                estrato=estrato,
            )
            segmentos[clave_segmento] = segmento

        # Parroquia
        clave_parroquia = (canton.pk, codigo_parroquia)
        parroquia = parroquias.get(clave_parroquia)

        if parroquia is None:
            parroquia = Parroquia.objects.create(
                codigo=codigo_parroquia,
                canton=canton,
            )
            parroquias[clave_parroquia] = parroquia

        identificador = Identificador(
            codigo=codigo,
            provincia=provincia,
            canton=canton,
            parroquia=parroquia,
            estrato=estrato,
            segmento=segmento,
            n_cuestionario=numero_cuestionario,
        )

        nuevos_identificadores.append(identificador)

    Identificador.objects.bulk_create(
        nuevos_identificadores,
        batch_size=2000,
    )

    identificadores.update({
        identificador.codigo: identificador
        for identificador in nuevos_identificadores
    })

    return identificadores

def get_valor_default(campo):
    if issubclass(campo, models.CharField):
        return '-'
    elif issubclass(campo, models.BooleanField):
        return False
    return -1

def cargar_csv(file_csv,modelo,year):
    data_frame = parsear_csv(file_csv)
    data_frame = normalizar_dataframe(data_frame,crear_mapa_alias(modelo))
    campos_modelo = obtener_campos_importables(modelo)
    campos_disponibles = campos_modelo.intersection(data_frame.columns)

    lineas = data_frame.to_dict(orient="records")
    tamano_bulk = int(max(len(lineas)*0.1,2000))
    codigos = {
        str(linea["Identificador"]).strip()
        for linea in lineas
    }
    with transaction.atomic():
        identificadores = crear_identificadores_en_lote(codigos)
        modelos_crear = []
        campos_booleanos = {
            campo.name
            for campo in modelo._meta.concrete_fields
            if isinstance(campo, models.BooleanField)
        }
        for linea in lineas:
            codigo = str(linea["Identificador"]).strip()
            datos_modelo = {
                campo: (
                    modelo._meta.get_field(campo).get_default()
                    if campo in modelo.get_atributos_incoherentes()
                    else convertir_booleano_encuesta(linea[campo])
                    if campo in campos_booleanos
                    else linea[campo]
                )
                for campo in campos_disponibles
            }

            modelos_crear.append(
                modelo(
                    identificador=identificadores[codigo],
                    anyo = year,
                    **datos_modelo,
                )
            )
        modelo.objects.bulk_create(modelos_crear, batch_size=tamano_bulk)

def get_all_models():
    from django.apps import apps
    modelos = list(apps.get_app_config('converter').get_models())
    modelos_a_excluir = ['Parametro', 'WatchFolder', 'Log', 'Estrato', 'Segmento', 'Canton', 'Parroquia', 'Identificador']
    return [m for m in modelos if m.__name__ not in modelos_a_excluir]

def get_atributos(modelo,app_label="converter"):
    try:
        ModeloRef = apps.get_model(app_label,modelo)
        return ModeloRef._meta.get_fields(),ModeloRef
    except LookupError:
        return "error"

def filtrar_modelo(modelo, filtros):
    operadores = {
        "=": "exact",
        "!=": "exact",
        ">": "gt",
        ">=": "gte",
        "<": "lt",
        "<=": "lte",
        "in range": "range",
        "contains": "icontains",
    }
    campos = [
        field.name
        for field in modelo._meta.concrete_fields
    ]
    query_set = modelo.objects.all()
    # recorro los atributos aplicando filtros si: 1º son atributos que deben mostrarse, 2º si tienen valor de filtro.
    atributos_relevantes = []
    for atributo, filtro in filtros.items():
        filtrar = filtro.get("filtrar")
        modo = filtro.get("modo")
        valor = filtro.get("valor")
        tipo = filtro.get("tipo")
        ### Si recibimos que no se filtran no se filtran entonces
        if not filtrar:
            continue
    
        ### Guardamos todos aquellos atributos que sean pedidos en la request
        atributos_relevantes.append(atributo)
        
        if tipo in ["IntegerField", "FloatField", "DecimalField", "BigAutoField"]:
            query_set = query_set.exclude(**{f"{atributo}__in": [-1]})
        elif tipo not in ["BooleanField"]:
            query_set = query_set.exclude(**{f"{atributo}__in": ["-1", "-"]})
        
        if valor in [None, ""]:
            continue
        if atributo not in campos or modo not in operadores:
            raise ValueError(f"Atributo '{atributo}' u operador '{modo}' no válido")
        condicion = {
            f"{atributo}__{operadores[modo]}": (valor if operadores[modo] != "range" else [item.strip() for item in str(valor).split(",")]) 
        }
        if modo == "!=":
            query_set = query_set.exclude(**condicion)
        else:
            query_set = query_set.filter(**condicion)
            
    
    return query_set, atributos_relevantes

def paginar_resultados(querysets, paginas, limite):
    from django.core.paginator import Paginator
    from django.db.models import QuerySet
    resultados = {}

    for clave, datos in querysets.items():
        # Las listas (resultados de cálculos) ya vienen ordenadas
        if isinstance(datos, QuerySet):
            datos = datos.order_by("pk")

        paginador = Paginator(datos, limite)
        # get_page tolera valores inválidos o fuera de rango (devuelve la 1ª / última página)
        pagina_actual = paginador.get_page(paginas.get(clave, 1))

        resultados[clave] = {
            "datos": list(pagina_actual.object_list),
            "paginacion": {
                "pagina": pagina_actual.number,
                "limite": limite,
                "total": paginador.count,
                "total_paginas": paginador.num_pages,
                "tiene_anterior": pagina_actual.has_previous(),
                "tiene_siguiente": pagina_actual.has_next(),
            },
        }

    return resultados