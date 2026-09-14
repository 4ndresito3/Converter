from django.shortcuts import render
from django.http import HttpResponse
from .tasks import *

from pathlib import Path

from django.conf import settings
from django.http import HttpResponse

# Create your views here
# TODO: fix this function for the new loading csv system
def API_cargar_csv(request):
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

    return HttpResponse("Carga iniciada", status=202)

def API_mostrar_formulario(request):
    return render(request, 'converter/pruebas_csv.html')