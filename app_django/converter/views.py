import os

from django.shortcuts import render
from django.http import HttpResponse
from .tasks import *

from pathlib import Path

from django.conf import settings
from django.http import HttpResponse

from .models import WatchFolder

# Create your views here
# TODO: fix this function for the new loading csv system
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
    return HttpResponse("Carga iniciada", status=202)
#    carpeta = Path(settings.MEDIA_ROOT) / "csv_temporales"
#    carpeta.mkdir(parents=True, exist_ok=True)
#
#    ruta_archivo = carpeta / f"{file_csv.name}"
#
#    with ruta_archivo.open("wb+") as destino:
#        for chunk in file_csv.chunks():
#            destino.write(chunk)
#
#    carga_asincrona.delay(str(ruta_archivo))
#
#    return HttpResponse("Carga iniciada", status=202)

def API_mostrar_formulario(request):
    return render(request, 'converter/pruebas_csv.html')