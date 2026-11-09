# Create your tasks here
from celery import shared_task
from .functions import *
from pathlib import Path
from django.conf import settings
from .models import *
from django.db import IntegrityError, OperationalError
from time import sleep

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


@shared_task(bind=True,max_retries=3, autoretry_for = [IntegrityError,OperationalError], default_retry_delay=3)
def carga_asincrona(self,ruta_csv):
    file_csv = Path(ruta_csv)

    try:
        modelo, year = csv_detection(file_csv.name)
        cargar_csv(file_csv, modelo, year)
    finally:
        borrar_fichero.apply_async(args=[ruta_csv],countdown=600)

@shared_task(queue="cola_borrar")
def borrar_fichero(ruta_csv):
    path = Path(ruta_csv)
    path.unlink(missing_ok=True)