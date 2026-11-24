from django.urls import path
from . import views
from . import dictionary_views

app_name = 'converter'

urlpatterns = [
    path("api/diccionarios/", dictionary_views.dictionary_catalog, name="dictionary_catalog"),
    path("api/diccionarios/asignar-alias/", dictionary_views.dictionary_assign_aliases, name="dictionary_assign_aliases"),
    path("api/diccionarios/<int:pk>/", dictionary_views.dictionary_detail, name="dictionary_detail"),
    path("subir_csv/", views.API_mostrar_formulario, name="subir_csv"),
    path("converter_csv/", views.API_cargar_csv, name="converter_csv"),
    path("comparar_tablas/", views.API_multitablas.as_view(), name="API_multitablas"),
    #path("estadisticas/", views.estadisticas, name="estadisticas"),
    #path("get_ventas_por_años/", views.get_ventas_year, name="ventas_por_años"),
    path("graficos/", views.pantalla_graficos, name="pantalla_graficos"),
    
    
    path("api/graficos/catalogo/",views.catalogo_graficos,name="catalogo_graficos"),
    path("api/graficos/", views.datos_grafico, name="datos_grafico"),
    path("api/graficos/tabla", views.API_datos_tabla, name = "API_datos_tabla"),
    path("api/fields/<str:app_label>/<str:model_name>/", views.API_auto_parametro_completo, name="auto_parametro"),
    path("api/filtros/<str:app_label>/<str:model_name>/",views.API_aplicar_filtros,name = "API_filtros"),
    path("api/calculos/<str:app_label>/<str:model_name>/",views.API_aplicar_calculos.as_view(), name = "API_calculos"),
]
