from django.shortcuts import render
from django.http import HttpResponse
from .functions import csv_detection, cargar_csv

# Create your views here.
def API_cargar_csv(request):
    file_csv = request.FILES.get('file')
    modelo,year = csv_detection(file_csv.name)
    cargar_csv(file_csv,modelo,year)
    return HttpResponse('Letsgoo')

def API_mostrar_formulario(request):
    return render(request, 'converter/pruebas_csv.html')