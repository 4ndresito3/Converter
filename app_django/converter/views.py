from django.contrib.admin import site
from django.shortcuts import render, redirect
from django.conf import settings
from django.http import HttpResponse
from .tasks import *

from pathlib import Path


# Create your views here
# TODO: fix this function for the new loading csv system
def API_procesar_csv(request):
    file_csv = request.FILES.get("file")

    if not file_csv:
        return HttpResponse("No se ha recibido ningún archivo", status=400)

    carpeta = Path(settings.MEDIA_ROOT) / "csv_temporales"
    carpeta.mkdir(parents=True, exist_ok=True)

    ruta_archivo = carpeta / f"{file_csv.name}"

    with ruta_archivo.open("wb+") as destino:
        for chunk in file_csv.chunks():
            destino.write(chunk)

    carga_asincrona.delay(str(ruta_archivo))

    return redirect("admin:index")

def API_mostrar_formulario(request):
    context = {
        **site.each_context(request),
        'title': 'Subir Fichero CSV'
    }
    return render(request, 'converter/pruebas_csv.html', context)