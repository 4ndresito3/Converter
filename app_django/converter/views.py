from django.contrib.admin import site
from django.shortcuts import render, redirect
from django.conf import settings
from django.http import HttpResponse
from .tasks import *

from django.shortcuts import render

from .models import *
from .functions import paginar_resultados
from collections import defaultdict

from django.db.models import Avg, Sum, Max, Min
from django.core.paginator import Paginator, EmptyPage
from django.http import JsonResponse
from django.views import View
from django.views.decorators.http import require_GET,require_POST
from .catalogo_graficos import obtener_catalogo_graficos
from pathlib import Path

import numpy as np  ## For percentile
import statistics   ## For mode
import json
import re
from .campos_modelo import tiene_provincia_identificador

def modelo_desde_clave(clave):
    """'ArbolDisperso_2' -> 'ArbolDisperso'. Solo quita un sufijo numérico final."""
    return re.sub(r"_\d+$", "", clave)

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

class API_multitablas(View):
    MAX_INSTANCIAS = 20

    operadores = {
        "sumatorio": Sum,
        "media": Avg,
        "agrupar": "",
        "moda": statistics.mode,
        "mediana": np.median,
        "percentil": lambda datos, q: np.percentile(datos, q),
    }

    def get(self, request, *args, **kwargs):
        context = {
            **site.each_context(request),
            'title': 'Comparar tablas',
            'modelos': {
                modelo.__name__: {
                    "atributos": {
                        field.name: {
                            "filtrar": False,
                            "modo": "",
                            "tipo": field.__class__.__name__,
                            "valor": "",
                        }
                        for field in get_atributos(modelo.__name__)[0]
                    },
                    "filtrar": False,
                }
                for modelo in get_all_models()
            },
        }
        return render(request, "converter/comparacion_tablas.html", context)

    def calcular(self, query_set, calculos_normales, calculos_percentil, resultados):
        for atributo, modo in calculos_normales:
            datos = list(
                query_set.exclude(**{f"{atributo}__isnull": True}).values_list(atributo, flat=True)
            )
            if not datos:
                resultados[f"{atributo}_{modo}"] = None
                continue
            val = self.operadores[modo](datos)
            resultados[f"{atributo}_{modo}"] = val.item() if hasattr(val, "item") else val

        for atributo, modo, valor in calculos_percentil:
            datos = list(
                query_set.exclude(**{f"{atributo}__isnull": True}).values_list(atributo, flat=True)
            )
            if not datos:
                resultados[f"{atributo}_p{valor}"] = None
                continue
            val = self.operadores[modo](datos, valor)
            resultados[f"{atributo}_p{valor}"] = val.item() if hasattr(val, "item") else val

        return resultados

    def agrupar(self, query_set, atributos_agrupar, calculos_orm, calculos_normales, calculos_percentil):
        # order_by(*atributos_agrupar) garantiza un GROUP BY limpio y orden estable al paginar
        qs_base = query_set.values(*atributos_agrupar).order_by(*atributos_agrupar)

        if calculos_orm:
            resultados_orm = qs_base.annotate(**calculos_orm)
        else:
            resultados_orm = qs_base.distinct()

        resultados = list(resultados_orm)
        loggear("DEBUG", f"Resultados ORM: {resultados_orm}")

        if not calculos_normales and not calculos_percentil:
            return resultados

        for fila in resultados:
            filtro_grupo = {attr: fila[attr] for attr in atributos_agrupar}
            qs_grupo = query_set.filter(**filtro_grupo)
            self.calcular(qs_grupo, calculos_normales, calculos_percentil, fila)

        return resultados

    def _procesar_calculos_modelo(self, query_set, atributos_calculo, atributos_filtrados):
        calculos_orm = {}
        calculos_normales = []
        calculo_percentil = []
        atributos_agrupar = []

        # Si el modelo se marcó entero sin filtrar atributos concretos, revisa todos los de cálculo
        atributos_objetivo = atributos_filtrados or list(atributos_calculo.keys())

        for atributo in atributos_objetivo:
            filtro = atributos_calculo.get(atributo)
            if not filtro:
                continue

            modo = (filtro.get("modo") or "").lower()
            if modo not in self.operadores:
                continue

            operacion = self.operadores[modo]
            if modo in ["sumatorio", "media"]:
                calculos_orm[f"{atributo}_{modo}"] = operacion(atributo)
            elif modo in ["moda", "mediana"]:
                calculos_normales.append((atributo, modo))
            elif modo == "percentil":
                valor = filtro.get("valor")
                if valor not in [None, ""]:
                    calculo_percentil.append((atributo, modo, int(valor)))
            elif modo == "agrupar":
                atributos_agrupar.append(atributo)

        if not (calculos_orm or calculos_normales or calculo_percentil or atributos_agrupar):
            return None

        if atributos_agrupar:
            return self.agrupar(
                query_set, atributos_agrupar, calculos_orm, calculos_normales, calculo_percentil
            )

        resultados = query_set.aggregate(**calculos_orm) if calculos_orm else {}
        resultados = self.calcular(query_set, calculos_normales, calculo_percentil, resultados)
        return [resultados]

    def post(self, request, *args, **kwargs):
        body_data = json.loads(request.body)
        filtros = body_data["filtrar"]
        calculos = body_data.get("calcular") or {}
        # Página por instancia: {"Pedido": 2, "Pedido_2": 1}; las ausentes usan la 1
        paginas = body_data.get("paginas")
        if not isinstance(paginas, dict):
            paginas = {}
        limite = int(body_data.get("limite", 100))

        if sum(1 for d in filtros.values() if d.get("filtrar")) > self.MAX_INSTANCIAS:
            return JsonResponse({"error": "Demasiadas instancias solicitadas"}, status=400)

        # La clave es la instancia ("ArbolDisperso", "ArbolDisperso_2"...);
        # el modelo real se obtiene quitando el sufijo numérico.
        filtrados = {}
        for clave, datos_instancia in filtros.items():
            if not datos_instancia.get("filtrar"):
                continue

            campos, modelo_ref = get_atributos(modelo_desde_clave(clave))
            if modelo_ref == "error":
                continue

            queryset, atributos_relevantes = filtrar_modelo(modelo_ref, datos_instancia["atributos"])
            # Guardamos también los campos válidos para validar los cálculos sin repetir la consulta
            filtrados[clave] = (queryset, atributos_relevantes, {c.name for c in campos})

        # Sin cálculos: tablas filtradas
        if not calculos:
            queryset_completa = {
                clave: qs.values(*atributos) if atributos else qs.values()
                for clave, (qs, atributos, _) in filtrados.items()
            }
            return JsonResponse({
                "resultados": paginar_resultados(queryset_completa, paginas, limite)
            })

        # Con cálculos: cada instancia usa SU entrada de "calcular" (misma clave)
        resultados_calculo = {}
        for clave, (queryset, _, validos) in filtrados.items():
            datos_calculo = calculos.get(clave)
            if not datos_calculo or not datos_calculo.get("filtrar"):
                continue

            atributos_calculo = {
                nombre: props
                for nombre, props in datos_calculo.get("atributos", {}).items()
                if nombre in validos and props.get("filtrar") and props.get("modo")
            }
            if not atributos_calculo:
                continue

            try:
                filas = self._procesar_calculos_modelo(
                    queryset, atributos_calculo, list(atributos_calculo)
                )
            except (ValueError, TypeError) as e:
                return JsonResponse({"error": f"{clave}: {e}"}, status=400)

            if filas:
                resultados_calculo[clave] = filas

        return JsonResponse({
            "resultados": paginar_resultados(resultados_calculo, paginas, limite)
        })

def API_auto_parametro_completo(request, app_label, model_name):
    try:
        ModeloRef = apps.get_model(app_label, model_name)
        
        display_data = {field.name: True for field in ModeloRef._meta.get_fields()}
        filtros_data = {
            field.name: {"filtrar": True, "modo": "", "tipo": field.__class__.__name__, "valor": ""} 
            for field in ModeloRef._meta.get_fields()
        }
        if tiene_provincia_identificador(ModeloRef):
            from .models import Provincias
            display_data["provincia"] = True
            filtros_data["provincia"] = {
                "filtrar": True, "modo": "Todo", "tipo": "CharField", "valor": [],
                "opciones": [nombre for _, nombre in Provincias.choices],
            }
            # Keep filters and generated tables in the admin's column order.
            modelo_admin = site._registry.get(ModeloRef)
            if modelo_admin is not None:
                columnas = modelo_admin.get_list_display(request)
                orden = [campo for campo in columnas if campo in filtros_data]
                orden.extend(campo for campo in filtros_data if campo not in orden)
                display_data = {campo: display_data[campo] for campo in orden}
                filtros_data = {campo: filtros_data[campo] for campo in orden}
        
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
            filtros = data.get("datos")
            pagina = int(data.get("pagina"))
            limite = int(data.get("limite"))
            
            query_set, atributos_relevantes = filtrar_modelo(modeloRef, filtros)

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
        except ValueError as error:
            return JsonResponse({"error": str(error)}, status=400)
    return JsonResponse({"status": "error" , "message": "Método no permitido"}, status = 405)

class API_aplicar_calculos(View):
    operadores = {
        "sumatorio": Sum,
        "media": Avg,
        
        "agrupar": "",
        
        "moda": statistics.mode,
        "mediana": np.median,
        
        "percentil": lambda datos, q: np.percentile(datos, q),
    }
    
    def calcular(self, query_set, calculos_normales, calculos_percentil, resultados):
        ### Reciba los calculos a hacer, la queryset sobre los calculos.
        for atributo, modo in calculos_normales:
            operacion = self.operadores[modo]
            resultados.update({f"{atributo}_{modo}": operacion(list(query_set.values_list(atributo,flat =True)))})
    
        for atributo, modo, valor in calculos_percentil:
            operacion = self.operadores[modo]
            resultados.update({f"{atributo}_p{valor}": operacion(list(query_set.values_list(atributo,flat =True)), valor)})
        return resultados
    
    def agrupar(self, query_set, atributos_agrupar, calculos_orm, calculos_normales, calculos_percentil):
        ### Recibir el dato a agrupar, la query a agrupar.
        if calculos_orm:
            resultados_orm = query_set.values(*atributos_agrupar).annotate(**calculos_orm)
        else:
            resultados_orm = query_set.values(*atributos_agrupar).distinct()
        resultados = list(resultados_orm)
        loggear("DEBUG", f"Resultados ORM: {resultados_orm}")
        if not calculos_normales and not calculos_percentil:
            return resultados
        
        for fila in resultados:
            filtro_grupo = {attr: fila[attr] for attr in atributos_agrupar}
            qs_grupo = query_set.filter(**filtro_grupo)
            
            self.calcular(qs_grupo, calculos_normales, calculos_percentil, fila)

        return resultados
    
    def post(self, request, app_label, model_name, *args, **kwargs):
        modelo = apps.get_model(app_label, model_name)
        
        data = json.loads(request.body)
        filtros = data.get("datos")
        query = data.get("query")
        pagina = int(data.get("pagina"))
        limite = int(data.get("limite"))
        
        try:
            query_set, atributos_relevantes = filtrar_modelo(modelo, filtros)
        except ValueError as error:
            return JsonResponse({"error": str(error)}, status=400)
        
        calculos_orm = {}
        calculos_normales = []
        calculo_percentil = []
        atributos_agrupar = []
        
        loggear("DEBUG", f"Query: {query}")
        for atributo, filtro in query.items():
            modo = filtro.get("modo")
            if not modo or modo.lower() not in self.operadores:
                continue
            modo = modo.lower()
            operacion = self.operadores[modo]
            if modo in ["sumatorio", "media"]:
                calculos_orm[f"{atributo}_{modo}"] = operacion(atributo)
            elif modo in ["moda", "mediana"]:
                calculos_normales.append((atributo,modo))
            elif modo == "percentil":
                valor = int(filtro.get("valor"))
                calculo_percentil.append((atributo, modo, valor))
            elif modo == "agrupar":
                atributos_agrupar.append(atributo)
        
        if atributos_agrupar: ### Con agrupacion
            datos_brutos = self.agrupar(query_set, atributos_agrupar, calculos_orm, calculos_normales, calculo_percentil)
        else: ### Sin agrupacion
            resultados = query_set.aggregate(**calculos_orm)
            resultados = self.calcular(query_set, calculos_normales, calculo_percentil, resultados)
            datos_brutos = [resultados]
        paginador = Paginator(datos_brutos, limite)
        pagina_actual = paginador.get_page(pagina)
        filas = list(pagina_actual.object_list)
        datos_finales = {clave: [fila.get(clave) for fila in filas] for clave in filas[0].keys()}
        loggear("DEBUG", f"Datos finales: {datos_finales}")
        # resultados = {atributo: [calculo] for atributo, calculo in resultados.items()}
        
        return JsonResponse({
            "datos": datos_finales,
            "paginacion": {
                "actual": pagina_actual.number,
                "total_paginas": paginador.num_pages,
                "total_registros": paginador.count,
                "hay_siguiente": pagina_actual.has_next(),
                "hay_anterior": pagina_actual.has_previous()
            }
        })
