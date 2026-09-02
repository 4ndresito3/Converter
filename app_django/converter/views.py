from django.shortcuts import render
from django.http import HttpResponse
import pandas as pd
from .models import *
from .functions import *

# Create your views here.
def API_cargar_csv(request):
    file_csv = request.FILES.get('file')
    modelo,_ = csv_detection(file_csv.name)
    cargar_csv(file_csv,modelo)
    return HttpResponse('Letsgoo')

def API_mostrar_formulario(request):
    return render(request, 'converter/pruebas_csv.html')