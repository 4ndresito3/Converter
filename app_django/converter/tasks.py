# Create your tasks here
from celery import shared_task
from .functions import *
from pathlib import Path
from django.conf import settings
from .models import *

@shared_task
def add(x, y):
    return x + y

@shared_task
def revisar_watchfolder():
    for watchfolder in WatchFolder.objects.all():
        ruta = Path(watchfolder.ruta)
        for archivo in ruta.iterdir():
            if archivo.is_file() and archivo.suffix.lower() == ".csv":
                archivo = archivo.rename(archivo.with_suffix(".csvprocesado"))
                #cargar archivo
                carga_asincrona.delay(str(archivo))


@shared_task
def carga_asincrona(ruta_csv):
    file_csv = Path(ruta_csv)

    try:
        modelo, year = csv_detection(file_csv.name)
        cargar_csv(file_csv, modelo, year)
    finally:
        file_csv.unlink(missing_ok=True)