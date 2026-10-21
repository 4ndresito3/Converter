from django.contrib.admin import site
from django.shortcuts import render, redirect
from django.conf import settings
from django.http import HttpResponse
from .tasks import *

from django.db.models import Count
from django.shortcuts import render

from .models import ArbolDisperso
from collections import defaultdict

from django.db.models import Avg, Sum
from django.core.paginator import Paginator, EmptyPage
from django.http import JsonResponse
from django.views.decorators.http import require_GET,require_POST
from .catalogo_graficos import obtener_catalogo_graficos
from pathlib import Path

import numpy as np
import json

from .models import WatchFolder

def API_cargar_csv(request):
    files_csv = request.FILES.getlist("file")

    if not files_csv:
        return HttpResponse("No se ha recibido ningún archivo", status=400)
    
    if any(Path(archivo.name).suffix.lower() != ".csv" for archivo in files_csv):
        return HttpResponse("Solo se permiten archivos CSV", status=400)
    
    watchfolder,_ = WatchFolder.objects.get_or_create(nombre = "descargado" , ruta = "/data/archivos_csv/descargados")
    carpeta = Path(watchfolder.ruta)
    carpeta.mkdir(parents=True,exist_ok=True)
    #Añadir los ficheros a la ruta
    for archivo in files_csv:
        nombre = Path(archivo.name).name
        destino = carpeta / nombre

        with destino.open("wb") as fichero:
            for bloque in archivo.chunks():
                fichero.write(bloque)
    return redirect("admin:index")

def API_mostrar_formulario(request):
    context = {
        **site.each_context(request),
        'title': 'Subir Fichero CSV'
    }
    return render(request, 'converter/pruebas_csv.html', context)

def API_auto_parametro_completo(request, app_label, model_name):
    try:
        ModeloRef = apps.get_model(app_label, model_name)
        
        display_data = {field.name: True for field in ModeloRef._meta.get_fields()}
        filtros_data = {
            field.name: {"filtrar": True, "modo": "", "tipo": field.__class__.__name__, "valor": ""} 
            for field in ModeloRef._meta.get_fields()
        }
        
        return JsonResponse({
            "display": display_data,
            "filtros": filtros_data
        })
    except LookupError:
        return JsonResponse({"error": "Modelo no encontrado"}, status=404)

def pantalla_graficos(request):
    context = {
        **site.each_context(request),
        'title': 'Gráficos'
    }
    return render(request, "converter/visualizador_datos.html",context)


@require_GET
def catalogo_graficos(request):
    catalogo = obtener_catalogo_graficos()

    resultado = [
        {
            "id": nombre,
            "etiqueta": configuracion["etiqueta"],
            "campos": [
                {
                    "id": nombre_campo,
                    **descripcion,
                }
                for nombre_campo, descripcion
                in configuracion["campos"].items()
            ],
        }
        for nombre, configuracion in catalogo.items()
    ]

    return JsonResponse({"modelos": resultado})

AGREGACIONES = {
    "media": Avg,
    "suma": Sum,
}

@require_GET
def API_datos_tabla(request):
    def error(mensaje):
        return JsonResponse({"error": mensaje}, status=400)

    modelo_id = request.GET.get("modelo", "").strip().lower()
    columna_1 = request.GET.get("columna1")
    columna_2 = request.GET.get("columna2")

    # Convertir los parámetros de texto a enteros.
    try:
        numero_pagina = int(request.GET.get("pagina", "1"))
        tamano_pagina = int(request.GET.get("tamano_pagina", "100"))
    except (TypeError, ValueError):
        return error("La página y el tamaño deben ser números enteros.")

    if numero_pagina < 1:
        return error("La página debe ser un entero positivo.")

    if not 100 <= tamano_pagina <= 1000:
        return error("El tamaño de página debe estar entre 100 y 1000.")

    # Validar el modelo.
    catalogo = obtener_catalogo_graficos()
    configuracion = catalogo.get(modelo_id)

    if configuracion is None:
        return error("El modelo seleccionado no está disponible.")

    # Validar las columnas.
    campos_disponibles = configuracion["campos"]

    if (
        columna_1 not in campos_disponibles
        or columna_2 not in campos_disponibles
    ):
        return error("Las columnas seleccionadas no están disponibles.")

    modelo = configuracion["modelo"]
    campos = list(dict.fromkeys([columna_1, columna_2]))

    queryset = (
        modelo.objects
        .order_by("pk")
        .values(*campos)
    )

    paginador = Paginator(queryset, tamano_pagina)

    try:
        pagina = paginador.page(numero_pagina)
    except EmptyPage:
        return error("La página solicitada no existe.")

    return JsonResponse({
        "columnas": [
            {
                "id": campo,
                "etiqueta": campos_disponibles[campo]["etiqueta"],
            }
            for campo in campos
        ],
        "filas": list(pagina.object_list),
        "pagina": pagina.number,
        "tamano_pagina": tamano_pagina,
        "total_paginas": paginador.num_pages,
        "total_registros": paginador.count,
        "hay_anterior": pagina.has_previous(),
        "hay_siguiente": pagina.has_next(),
    })

@require_GET
def datos_grafico(request):
    modelo_id = request.GET.get("modelo")
    campo_x = request.GET.get("x")
    campo_y = request.GET.get("y")
    tipo = request.GET.get("tipo", "bar")
    agregacion = request.GET.get("agregacion", "media")

    def error(mensaje):
        return JsonResponse({"error": mensaje}, status=400)

    catalogo = obtener_catalogo_graficos()
    configuracion = catalogo.get(modelo_id)

    if configuracion is None:
        return error("Modelo no permitido.")

    campos = configuracion["campos"]

    if campo_x not in campos or campo_y not in campos:
        return error("Atributos no permitidos.")

    if tipo not in {"bar", "line", "scatter", "boxplot"}:
        return error("Tipo de gráfico no permitido.")

    info_x = campos[campo_x]
    info_y = campos[campo_y]

    if info_y["tipo"] != "numero":
        return error("El atributo Y debe ser numérico.")

    if tipo == "scatter":
        if info_x["tipo"] != "numero":
            return error("Dispersión necesita dos atributos numéricos.")
    else:
        if info_x["tipo"] != "grupo":
            return error("Selecciona un atributo de agrupación para X.")

        if tipo == "line" and not info_x.get("ordenado", False):
            return error("Líneas necesita un atributo X con orden natural.")

    modelo = configuracion["modelo"]

    # Aplica aquí también los permisos y filtros propios de tu aplicación.
    queryset = modelo.objects.all()

    queryset = queryset.filter(**{
        f"{campo_x}__isnull": False,
        f"{campo_y}__isnull": False,
    })

    opcion = {
        "tooltip": {"trigger": "item", "confine": True},
        "grid": {
            "left": 80,
            "right": 110,
            "top": 65,
            "bottom": 75,
            "containLabel": True,
        },
        "xAxis": {
            "type": "value" if tipo == "scatter" else "category",
            "name": info_x["etiqueta"],
            "nameLocation": "middle",
            "nameGap": 35,
        },
        "yAxis": {
            "type": "value",
            "name": info_y["etiqueta"],
        },
    }

    aviso = ""

    if tipo in {"bar", "line"}:
        funcion = AGREGACIONES.get(agregacion)

        if funcion is None:
            return error("Agregación no permitida.")

        filas = list(
            queryset
            .order_by()
            .values(campo_x)
            .annotate(resultado=funcion(campo_y))
            .order_by(campo_x)[:101]
        )

        if len(filas) > 100:
            return error("Hay más de 100 grupos. Reduce la consulta.")

        if not filas:
            return error("No hay datos para esta selección.")

        opcion["xAxis"]["data"] = [
            str(fila[campo_x]) for fila in filas
        ]

        opcion["series"] = [{
            "name": f"{agregacion.capitalize()} de {info_y['etiqueta']}",
            "type": tipo,
            "data": [float(fila["resultado"]) for fila in filas],
        }]

    else:
        # Límite explícito: no se representa una muestra sesgada
        # ni se calculan cuartiles sobre datos truncados.
        filas = list(
            queryset
            .order_by(campo_x, "pk")
            .values_list(campo_x, campo_y)[:50001]
        )

        if len(filas) > 50000:
            return error(
                "La selección supera 50.000 registros. "
                "Añade filtros antes de representarla."
            )

        if not filas:
            return error("No hay datos para esta selección.")

        if tipo == "scatter":
            opcion["series"] = [{
                "name": info_y["etiqueta"],
                "type": "scatter",
                "symbolSize": 5,
                "itemStyle": {"opacity": 0.5},
                "data": [
                    [float(x), float(y)] for x, y in filas
                ],
            }]

        else:
            grupos = defaultdict(list)

            for x, y in filas:
                grupos[str(x)].append(float(y))

            if len(grupos) > 100:
                return error("Hay más de 100 grupos. Reduce la consulta.")

            etiquetas = []
            cajas = []
            atipicos = []

            for etiqueta, valores in grupos.items():
                array = np.asarray(valores, dtype=float)
                array = array[np.isfinite(array)]

                if array.size == 0:
                    continue

                indice = len(etiquetas)
                etiquetas.append(etiqueta)

                q1, mediana, q3 = np.percentile(array, [25, 50, 75])
                rango = q3 - q1
                limite_inferior = q1 - 1.5 * rango
                limite_superior = q3 + 1.5 * rango

                interiores = array[
                    (array >= limite_inferior)
                    & (array <= limite_superior)
                ]

                inferior = float(interiores.min())
                superior = float(interiores.max())

                cajas.append([
                    inferior,
                    float(q1),
                    float(mediana),
                    float(q3),
                    superior,
                ])

                exteriores = array[
                    (array < limite_inferior)
                    | (array > limite_superior)
                ]

                atipicos.extend(
                    [indice, float(valor)] for valor in exteriores
                )

            if not cajas:
                return error("No hay valores numéricos válidos.")

            opcion["xAxis"]["data"] = etiquetas

            opcion["series"] = [
                {
                    "name": "Distribución",
                    "type": "boxplot",
                    "data": cajas,
                    "boxWidth": [25, 70],
                    "itemStyle": {
                        "color": "#bfdbfe",
                        "borderColor": "#2563eb",
                        "borderWidth": 2,
                    },
                },
                {
                    "name": "Valores atípicos",
                    "type": "scatter",
                    "data": atipicos,
                    "symbolSize": 4,
                    "itemStyle": {
                        "color": "#f97316",
                        "opacity": 0.5,
                    },
                },
            ]

            # Zoom inicial calculado según los bigotes.
            inferior = min(caja[0] for caja in cajas)
            superior = max(caja[4] for caja in cajas)
            margen = max(
                (superior - inferior) * 0.1,
                abs(superior) * 0.01,
                0.01,
            )

            opcion["dataZoom"] = [{
                "type": "slider",
                "yAxisIndex": 0,
                "orient": "vertical",
                "right": 15,
                "filterMode": "none",
                "rangeMode": ["value", "value"],
                "startValue": inferior - margen,
                "endValue": superior + margen,
            }]

            aviso = (
                "Vista ampliada alrededor de los bigotes. "
                "Los atípicos fuera del intervalo siguen en los datos."
            )

    return JsonResponse({
        "opcion": opcion,
        "aviso": aviso,
    })


@require_POST
def API_aplicar_filtros(request,app_label, model_name):
    if request.method == 'POST':
        try:
            _,modeloRef = get_atributos(model_name,app_label)
            if modeloRef == "error":  return JsonResponse({"error": "Modelo no encontrado"}, status=404)

            data = json.loads(request.body)
            filtros = data.get("filtros")
            pagina = int(data.get("pagina"))
            limite = int(data.get("limite"))
            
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
                for field in modeloRef._meta.concrete_fields
            ]

            query_set = modeloRef.objects.all()

            # recorro los atributos aplicando filtros si: 1º son atributos que deben mostrarse, 2º si tienen valor de filtro.
            atributos_relevantes = []
            for atributo, filtro in filtros.items():
                filtrar = filtro.get("filtrar")
                modo = filtro.get("modo")
                valor = filtro.get("valor")
                
                ### Si recibimos que no se filtran no se filtran entonces
                if not filtrar:
                    continue
                
                ### Guardamos todos aquellos atributos que sean pedidos en la request
                atributos_relevantes.append(atributo)
                
                if valor is None or valor == "":
                    continue
                if atributo not in campos or modo not in operadores:
                    return JsonResponse(
                        {"error": "Atributo u operador no válido"},
                        status=400,
                    )

                condicion = {
                    f"{atributo}__{operadores[modo]}": (valor if operadores[modo] != "range" else [item.strip() for item in str(valor).split(",")]) 
                }

                if modo == "!=":
                    query_set = query_set.exclude(**condicion)
                else:
                    query_set = query_set.filter(**condicion)

            paginador = Paginator(query_set.order_by("pk").values(*atributos_relevantes), limite)
            pagina_actual = paginador.get_page(pagina)
            filas = list(pagina_actual.object_list)

            datos_filtrados = {
                campo: [fila[campo] for fila in filas]
                for campo in atributos_relevantes
            }

            return JsonResponse({
                "datos": datos_filtrados,
                "paginacion": {
                    "actual": pagina_actual.number,
                    "total_paginas": paginador.num_pages,
                    "total_registros": paginador.count,
                    "hay_siguiente": pagina_actual.has_next(),
                    "hay_anterior": pagina_actual.has_previous()
                }
            })

        except json.JSONDecodeError:
            return JsonResponse({"status": "error", "message": "JSON invalid"}, status=404)
    return JsonResponse({"status": "error" , "message": "Método no permitido"}, status = 405)


## Ignorar de momento
@require_POST
def API_operaciones(request):
    if request.method == 'POST':
        try: # ¿me pasan otra vez el modelo y la tabla o los datos en formato JSON?
            #voy a asumir que me vuelven a pasar todo
            modelo = request.GET.get("modelo")
            _,modeloRef = get_atributos(modelo)
            if modeloRef == "error":  return JsonResponse({"error": "Modelo no encontrado"}, status=404)

            data = json.load(request.body)
            #   {
            #       "filtros": [
            #           {
            #               "atributo": "whatever",
            #               "modos": "whatever1,whatever2",
            #               "operacion": ""
            #           }
            #       ],
            #       
            #   }
            datos = data.get("filtros")
            resultado_final = list
            for dato in datos:
                atributo = dato["atributo"]
                modos = dato["modos"].split(",")
                operacion = dato["operacion"]
                # ¿se puede aplicar todos los modos a la vez?
                for modo in modos:
                    query_set = modeloRef.objects.exclude(-1,"-").filter(atributo = "f{modo}")
                campos = query_set.objects.values_list(atributo,flat=True)
                cont = 0
                for campo in campos:
                    # de momento, haré sólo suma y media
                    total += campo
                    cont += 1
                if operacion == "Media":
                    total = total/cont
                resultado_final.append([atributo,total])
        except:
            return JsonResponse({"status": "error", "message": "JSON invalid"}, status=404)
    return JsonResponse({"status": "error" , "message": "Método no permitido"}, status = 405)