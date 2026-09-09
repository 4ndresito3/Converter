from django.urls import path
from . import views

app_name = 'converter'

urlpatterns = [
    path("subir_csv/", views.API_mostrar_formulario, name="subir_csv"),
    path("converter_csv/", views.API_procesar_csv, name="converter_csv")
]