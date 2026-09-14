# Create your tasks here
from celery import shared_task
from .functions import *
from pathlib import Path

@shared_task
def add(x, y):
    return x + y

@shared_task
def carga_asincrona(ruta_csv):
    file_csv = Path(ruta_csv)

    try:
        modelo, year = csv_detection(file_csv.name)
        cargar_csv(file_csv, modelo, year)
    finally:
        file_csv.unlink(missing_ok=True)