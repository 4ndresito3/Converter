from django.shortcuts import render
import pandas as pd
from .models import *

# Create your views here.
def API_cargar_csv(request):
    def cargar_arbol_disperso(linea, id):
        ArbolDisperso.objects.create(identificador = id, 
                                     numero_terreno = linea[5],
                                     numero_linea = linea[6],
                                     clave_cultivo = linea[7],
                                     numero_arboles = linea[8],
                                     cantidad_cosechada = linea[9],
                                     nombre_unidad_cosecha = linea[10],
                                     libras_unidad_cosecha = linea[11],
                                     estado_primario_cosecha = linea[12],
                                     cantidad_vendida = linea[13],
                                     nombre_unidad_venta = linea[14],
                                     libras_unidad_venta = linea[15],
                                     estado_primario_venta = linea[16],
                                     autoconsumo = linea[17],
                                     clave_cultivo_publicacion = linea[18],
                                     produccion_tm = linea[19],
                                     ventas_totales = linea[20],
                                     total_nacional = linea[21],
                                     factor_expansion = linea[22]
                                    )
    file_csv = request.FILES.get('file.csv')
    data_frame = pd.read_csv(file_csv)
    headers = data_frame[0]
    for linea in data_frame[1:]:
        id = Identificador.objects.create(codigo = linea[0])
        cargar_arbol_disperso(linea = linea, id = id)