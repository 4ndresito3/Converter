# Create your tasks here
from celery import shared_task
from .functions import *
from pathlib import Path
from django.conf import settings
from .models import *
from django.db import IntegrityError, OperationalError, transaction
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


def comprobar_claves(file_csv, diccionario):
    data_frame = parsear_csv(file_csv)

    campos = {
        alias
        for aliases in diccionario.campos.values()
        for alias in aliases
    }

    return [
        col for col in data_frame.columns
        if col not in campos and col not in {"Identificador", *CODIGOS_CSV}
    ]

@shared_task(bind=True,max_retries=3, autoretry_for = [IntegrityError,OperationalError], default_retry_delay=3)
def carga_asincrona(self,ruta_csv):
    file_csv = Path(ruta_csv)
    carga_completada = False
    try:
        modelo, year = csv_detection(file_csv.name)
        #comprobar si todos las claves están en el diccionario
        # Share the row lock with alias assignment so imports cannot overwrite
        # each other's pending headers or restore already resolved aliases.
        with transaction.atomic():
            diccionario = Diccionarios.objects.select_for_update().get(modelo=modelo.__name__)
            claves = comprobar_claves(file_csv, diccionario)
            if claves:
                pendientes = diccionario.claves_faltantes or {}
                if isinstance(pendientes, list):
                    pendientes = {"": pendientes}
                pendientes[file_csv.name] = claves
                diccionario.claves_faltantes = pendientes
                diccionario.save(update_fields=["claves_faltantes"])
        if claves:
            raise ValueError(
                f"Alguno de los campos no se encuentran en el diccionario del modelo: {modelo}. Añadalo/s para poder terminar la carga"
            )
        cargar_csv(file_csv, modelo, year)
        carga_completada = True
    except ValueError as error:
        loggear("ERROR", f"{file_csv.name}: {error}")
        raise
    finally:
        if carga_completada:
            borrar_fichero.apply_async(args=[ruta_csv],countdown=600)

@shared_task(queue="cola_borrar")
def borrar_fichero(ruta_csv):
    path = Path(ruta_csv)
    path.unlink(missing_ok=True)
