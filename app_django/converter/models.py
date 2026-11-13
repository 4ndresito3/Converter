from django.db import models
from django.utils.safestring import mark_safe
from django.core.validators import MinValueValidator, MaxValueValidator
from .functions import get_all_models, get_valor_default
from functools import partial

class Log(models.Model):
    fecha = models.DateTimeField(auto_now_add = True)
    tipo = models.CharField(max_length=255)
    mensaje = models.TextField()

class WatchFolder(models.Model):
    ruta = models.CharField(max_length = 255, verbose_name= "Ruta")
    nombre = models.CharField(max_length = 255, verbose_name= "Nombre watch folder")

class Parametro(models.Model):
    modelo = models.CharField(max_length=255, choices=get_all_models,verbose_name = "Modelo al que referencia")
    display = models.JSONField(default=partial(dict, campo=models.JSONField))
    filtros = models.JSONField(default=partial(dict, campo=models.JSONField), help_text=mark_safe(
            "Indica qué campos se pueden filtrar y con qué operador.<br>"
            "<b>Modos permitidos:</b> <code>exact, iexact, contains, icontains, in, gt, gte, lt, lte, startswith, istartswith, endswith, iendswith, isnull, range</code>.<br>"
            "<b>Ejemplo de uso:</b> <code>{\"nombre_campo\": {\"filtrar\": true, \"modo\": \"icontains\"}}</code>"
        ))

class Provincias(models.TextChoices):
    AZUAY = '01', 'AZUAY'
    BOLIVAR = '02', 'BOLIVAR'
    CAÑAR = '03', 'CAÑAR'
    CARCHI = '04', 'CARCHI'
    COTOPAXI = '05', 'COTOPAXI'
    CHIMBORAZO = '06', 'CHIMBORAZO'
    EL_ORO = '07', 'EL ORO'
    ESMERALDAS = '08', 'ESMERALDAS'
    GUAYAS = '09', 'GUAYAS'
    IMBABURA = '10', 'IMBABURA'
    LOJA  = '11', 'LOJA '
    LOS_RIOS = '12', 'LOS RIOS'
    MANABI = '13', 'MANABI'
    MORONA_SANTIAGO = '14', 'MORONA SANTIAGO'
    NAPO = '15', 'NAPO'
    PASTAZA = '16', 'PASTAZA'
    PICHINCHA = '17', 'PICHINCHA'
    TUNGURAHUA = '18', 'TUNGURAHUA'
    ZAMORA_CHINCHIPE = '19', 'ZAMORA CHINCHIPE'
    GALAPAGOS = '20', 'GALAPAGOS'
    SUCUMBIOS = '21', 'SUCUMBIOS'
    ORELLANA = '22', 'ORELLANA'
    SANTO_DOMINGO_TSACHILAS = '23', 'SANTO DOMINGO DE LOS TSACHILAS'
    SANTA_ELENA = '24', 'SANTA ELENA'
    ZONAS_NO_DELIMITADAS = '90', 'ZONAS NO DELIMITADAS'

class Estrato(models.Model):
    codigo = models.CharField(max_length=2)
    descripcion = models.CharField(max_length=255, blank = True)

class Segmento(models.Model):
    codigo = models.CharField(max_length = 5)
    estrato = models.ForeignKey(Estrato, on_delete = models.DO_NOTHING)

### Municipio
class Canton(models.Model):
    codigo = models.CharField(max_length = 2)
    provincia = models.CharField(max_length= 2,choices = Provincias.choices)
    nombre = models.CharField(max_length = 50, default = '-')

### Barrio/Distrito/Pedanía
class Parroquia(models.Model):
    codigo = models.CharField(max_length = 2)
    canton = models.ForeignKey(Canton, on_delete = models.DO_NOTHING)
    nombre = models.CharField(max_length = 100, default = '-')
    # tipo URBANA | RURAL

class Identificador(models.Model):
    codigo = models.CharField(max_length = 17, unique = True, primary_key = True)
    provincia = models.CharField(max_length = 2, choices = Provincias.choices)
    canton = models.ForeignKey(Canton, on_delete = models.DO_NOTHING)
    parroquia = models.ForeignKey(Parroquia, on_delete = models.DO_NOTHING)
    estrato = models.ForeignKey(Estrato, on_delete = models.DO_NOTHING)
    segmento = models.ForeignKey(Segmento, on_delete = models.DO_NOTHING)
    n_cuestionario = models.CharField(max_length=4)

class Diccionarios(models.Model):
    modelo = models.CharField(
        max_length=100,
        unique=True
    )
    campos = models.JSONField(default=dict)
    claves_faltantes = models.JSONField(default=list, blank=True, null=True)

    def __str__(self):
        return self.modelo

class ArbolDisperso(models.Model):
    identificador = models.ForeignKey(Identificador, null=False, on_delete=models.DO_NOTHING, default=partial(get_valor_default, campo=models.ForeignKey))
    anyo = models.IntegerField(verbose_name='Año', default=partial(get_valor_default, campo=models.IntegerField))

    numero_terreno = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    numero_linea = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    clave_cultivo = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    numero_arboles = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    cantidad_cosechada = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    nombre_unidad_cosecha = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    libras_unidad_cosecha = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    estado_primario_cosecha = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    cantidad_vendida = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    nombre_unidad_venta = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    libras_unidad_venta = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    estado_primario_venta = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    autoconsumo = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    clave_cultivo_publicacion = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    produccion_tm = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    #atributos de otro años
    #2016
    claves_cultivo_un_solo_estado_primario = models.IntegerField(verbose_name='Claves de cultivos en un solo estado primario', default=partial(get_valor_default, campo=models.IntegerField))
    superficie_total_terrenos = models.CharField(max_length=255, verbose_name='Superficie total de los terrenos', default=partial(get_valor_default, campo=models.CharField))
    #2024
    ventas_ton_metricas_ac = models.IntegerField(verbose_name='Ventas toneladas métricas ac', default=partial(get_valor_default, campo=models.IntegerField))
    ventas_ton_metricas_int = models.IntegerField(verbose_name='Ventas toneladas métricas int', default=partial(get_valor_default, campo=models.IntegerField))
    #
    ventas_totales = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    total_nacional = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    factor_expansion = models.FloatField(max_length=18, default=partial(get_valor_default, campo=models.FloatField))

    factor_arboles_dispersos = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    venta_mercado_nacional = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    def get_atributos_incoherentes():
        return ["total_nacional"]

    def get_lista_alias():
        config = Diccionarios.objects.get(modelo="ArbolDisperso")
        return config.campos

class AveCampo(models.Model):
    identificador = models.ForeignKey(Identificador, null=False, on_delete=models.DO_NOTHING, default=partial(get_valor_default, campo=models.ForeignKey))
    anyo = models.IntegerField(verbose_name='Año', default=partial(get_valor_default, campo=models.IntegerField))
    
    # Existencia de Aves de Campo
    existencia_gallos_gallinas = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    existencia_pollos_pollitas = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    existencia_patos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    existencia_pavos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    # Ventas y Consumo
    consumo_aves_campo = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    
    ventas_gallos_gallinas = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    ventas_pollos_pollitas = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    ventas_patos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    ventas_pavos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    
    autoconsumo_gallos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    autoconsumo_pollos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    autoconsumo_patos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    autoconsumo_pavos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    # Producción de Huevos
    produccion_destinos_huevos = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    produccion_huevos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    autoconsumo_huevos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    ventas_huevos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    otros_destinos_huevos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    # Variables de Región
    region_sierra = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    region_costa = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    region_amazonia = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    zona_no_delimitada = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    
    # Totales y Agrupaciones (Sin rango específico definido en el Excel, se permiten nulos/en blanco si el dato puede faltar)
    total_nacional = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    total_general = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    
    ventas_totales_gallos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    autoconsumo_totales_gallos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    
    ventas_totales_pollos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    autoconsumo_totales_pollos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    
    ventas_totales_patos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    autoconsumo_totales_patos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    
    ventas_totales_pavos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    autoconsumo_totales_pavos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    
    total_existencia_aves = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    total_ventas_aves = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    total_autoconsumo_aves = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    
    # Variable Estadística
    factor_expansion = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    autoconsumo_declarado_gallos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    autoconsumo_declarado_pollos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    autoconsumo_declarado_patos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    autoconsumo_declarado_pavos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    superficie_cuestionario = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    def get_atributos_incoherentes():
        return ["total_nacional","total_existencia_aves","total_ventas_aves","total_autoconsumo_aves"]
    
    def get_lista_alias():
        config = Diccionarios.objects.get(modelo="AveCampo")
        return config.campos

class AvePlantel(models.Model):
    # Posición 1: Identificador
    identificador = models.ForeignKey(Identificador, null=False, on_delete=models.DO_NOTHING, default=partial(get_valor_default, campo=models.ForeignKey))
    anyo = models.IntegerField(verbose_name='Año', default=partial(get_valor_default, campo=models.IntegerField))

    # Posición 6: Actividad
    actividad_plantel = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    # Posiciones 7-12: Capacidad instalada
    capacidad_gallinas_ponedoras = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    capacidad_gallinas_reproductoras = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    capacidad_pollos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    capacidad_avestruces = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    capacidad_pavos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    capacidad_codornices = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    # Posiciones 13-18: Existencia
    existencia_gallinas_ponedoras = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    existencia_gallinas_reproductoras = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    existencia_pollos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    existencia_avestruces = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    existencia_pavos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    existencia_codornices = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    # Posiciones 19-24: Total anual
    total_anual_gallinas_ponedoras = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    total_anual_gallinas_reproductoras = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    total_anual_pollos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    total_anual_avestruces = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    total_anual_pavos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    total_anual_codornices = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    # Posición 25: Vendió o consumió aves
    vendio_o_consumio_aves = models.BooleanField(verbose_name='Vendió y/o consumió aves de planteles', default=partial(get_valor_default, campo=models.BooleanField))

    # Posiciones 26-31: Autoconsumo declarado
    autoconsumo_gallinas_ponedoras = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    autoconsumo_gallinas_reproductoras = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    autoconsumo_pollos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    autoconsumo_avestruces = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    autoconsumo_pavos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    autoconsumo_codornices = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    # Posiciones 32-37: Ventas de aves faenadas
    ventas_carne_gallinas_ponedoras = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    ventas_carne_gallinas_reproductoras = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    ventas_carne_pollos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    ventas_carne_avestruces = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    ventas_carne_pavos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    ventas_carne_codornices = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    # Posiciones 38-43: Ventas de aves en pie
    ventas_pie_gallinas_ponedoras = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    ventas_pie_gallinas_reproductoras = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    ventas_pie_pollos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    ventas_pie_avestruces = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    ventas_pie_pavos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    ventas_pie_codornices = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    # Posiciones 44-49: Producción de huevos
    hubo_produccion_huevos_aves = models.BooleanField(verbose_name='Hubo producción, autoconsumo, ventas y otros destinos de huevos', default=partial(get_valor_default, campo=models.BooleanField))
    produccion_huevos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    autoconsumo_huevos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    ventas_huevos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    otros_destinos_huevos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    meses_recoge_huevos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    # Posiciones 50-54: Producción de huevos de codorniz
    hubo_produccion_huevos_codorniz = models.BooleanField(verbose_name='Hubo producción, autoconsumo, ventas y otros destinos de huevos de codorniz', default=partial(get_valor_default, campo=models.BooleanField))
    produccion_huevos_codorniz = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    autoconsumo_huevos_codorniz = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    ventas_huevos_codorniz = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    otros_destinos_huevos_codorniz = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    # Posiciones 55-56: Vacunación y enfermedades
    aplico_vacunacion = models.BooleanField(verbose_name='Vacunación', default=partial(get_valor_default, campo=models.BooleanField))
    principal_enfermedad = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    # Posiciones 57-60: Región
    region_sierra = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    region_costa = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    region_amazonia = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    zona_no_delimitada = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    # Posiciones 61-62: Totales generales
    total_nacional = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    total_aves = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    # Posiciones 63-68: Número total de aves vendidas
    numero_aves_vendidas_gallinas_ponedoras = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    numero_aves_vendidas_gallinas_reproductoras = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    numero_aves_vendidas_pollos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    numero_aves_vendidas_avestruces = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    numero_aves_vendidas_pavos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    numero_aves_vendidas_codornices = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    # Posiciones 69-80: Ventas y autoconsumo totales
    ventas_totales_gallinas_ponedoras = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    autoconsumo_total_gallinas_ponedoras = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    ventas_totales_gallinas_reproductoras = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    autoconsumo_total_gallinas_reproductoras = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    ventas_totales_pollos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    autoconsumo_total_pollos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    ventas_totales_avestruces = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    autoconsumo_total_avestruces = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    ventas_totales_pavos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    autoconsumo_total_pavos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    ventas_totales_codornices = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    autoconsumo_total_codornices = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    # Posiciones 81-83: Totales
    total_existencia = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    total_ventas = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    total_autoconsumo = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    # Posición 84: Factor de expansión
    factor_expansion = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    superficie_cuestionario = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    factor_expansion_pollos_huevos = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    factor_expansion_pollos_engorde = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    def get_atributos_incoherentes():
        return ["total_nacional","total_existencia","total_ventas","total_autoconsumo"]
    
    def get_lista_alias():
        config = Diccionarios.objects.get(modelo="AvePlantel")
        return config.campos

class CaracteristicaGeneral(models.Model):
    # Variables Identificadoras
    identificador = models.ForeignKey(Identificador, null=False, on_delete=models.DO_NOTHING, default=partial(get_valor_default, campo=models.ForeignKey))
    anyo = models.IntegerField(verbose_name='Año', default=partial(get_valor_default, campo=models.IntegerField))

    # Características del Productor / UPA (Rango 1 a 2 convertido a Boolean)
    vive_en_el_predio_la_persona_productora = models.BooleanField(verbose_name='Vive en el predio la persona productora', default=partial(get_valor_default, campo=models.BooleanField))
    terrenos_dentro_del_segmento = models.BooleanField(verbose_name='Terrenos dentro del segmento', default=partial(get_valor_default, campo=models.BooleanField))
    
    # Distancia
    distancia_de_la_upa_a_la_vivienda = models.FloatField(verbose_name='Distancia de la UPA a la vivienda', default=partial(get_valor_default, campo=models.FloatField))

    # Demografía del Productor
    sexo = models.CharField(max_length=255, verbose_name='Sexo', help_text='1: Opción A, 2: Opción B (Ej. 1:Hombre, 2:Mujer)', default=partial(get_valor_default, campo=models.CharField))
    edad = models.IntegerField(verbose_name='Edad', default=partial(get_valor_default, campo=models.IntegerField))
    rango_de_edad = models.CharField(max_length=255, verbose_name='Rango de edad', default=partial(get_valor_default, campo=models.CharField))
    
    # Opciones de Catálogo (Rango extendido o especial)
    definicion_segun_cultura_y_costumbres = models.CharField(max_length=255, verbose_name='Definición según cultura y costumbres', default=partial(get_valor_default, campo=models.CharField))
    instruccion_formal = models.CharField(max_length=255, verbose_name='Instrucción formal (catálogo completo)', default=partial(get_valor_default, campo=models.CharField))
    instruccion_formal_agrupada = models.CharField(max_length=255, verbose_name='Instrucción formal (agrupada)', default=partial(get_valor_default, campo=models.CharField))

    # Servicios y Equipamiento (Rango 1 a 2 convertido a Boolean)
    seguro_social_campesino = models.BooleanField(verbose_name='Seguro social campesino', default=partial(get_valor_default, campo=models.BooleanField))
    dispone_de_computador = models.BooleanField(verbose_name='Dispone de computador', default=partial(get_valor_default, campo=models.BooleanField))
    dispone_de_telefono_inteligente = models.BooleanField(verbose_name='Dispone de telefono inteligente', default=partial(get_valor_default, campo=models.BooleanField))
    dispone_de_internet = models.BooleanField(verbose_name='Dispone de internet', default=partial(get_valor_default, campo=models.BooleanField))

    # Datos de Superficie
    superficie_total = models.FloatField(verbose_name='Superficie total', default=partial(get_valor_default, campo=models.FloatField))
    unidad_de_medida_de_los_terrenos = models.CharField(max_length=255, verbose_name='Unidad de medida de los terrenos', default=partial(get_valor_default, campo=models.CharField))
    superficie_total_en_hectareas = models.FloatField(verbose_name='Superficie total en hectareas', default=partial(get_valor_default, campo=models.FloatField))

    # Clasificaciones Generales
    rango_de_tamano_de_upa = models.CharField(max_length=255, verbose_name='Rango de Tamaño de UPA', default=partial(get_valor_default, campo=models.CharField))
    definicion_de_productor = models.BooleanField(verbose_name='Definición de productor', default=partial(get_valor_default, campo=models.BooleanField))

    #atributos nuevos
    #2021
    cedula_persona_responsable = models.IntegerField(verbose_name='Cédula o RUC de la persona Productora o Responsable', default=partial(get_valor_default, campo=models.IntegerField))
    region_sierra = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    region_costa = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    region_amazonia = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    total_nacional = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    #2023
    observacion_sobre_cedula = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    anio_encuesta = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    codigo_encuesta = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    def get_atributos_incoherentes():
        return []
    
    def get_lista_alias():
        config = Diccionarios.objects.get(modelo="CaracteristicaGeneral")
        return config.campos

class CultivoPermanente(models.Model):
    identificador = models.ForeignKey(Identificador, null=False, on_delete=models.DO_NOTHING, default=partial(get_valor_default, campo=models.ForeignKey))
    anyo = models.IntegerField(verbose_name='Año', default=partial(get_valor_default, campo=models.IntegerField))
    
    # Información Básica del Cultivo
    numero_de_linea = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    clave_de_cultivo_campo = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    numero_de_terreno = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    condicion_de_cultivo_campo = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    orden_de_asociamiento = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    edad_de_la_plantacion_campo = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    
    # Distancias (en metros)
    distancia_entre_plantas_1 = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    distancia_entre_plantas_2 = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    semillas_de_mas_uso_campo = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    # Superficies (en Hectáreas)
    superficie_plantada_hectareas = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    superficie_en_edad_productiva_hectareas = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    superficie_cosechada_hectareas = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    razon_de_perdida_de_superficie_campo = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    
    # Cosecha y Afectación
    cantidad_cosechada = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    nombre_de_la_unidad_de_cosecha = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    equivalencia_en_libras_de_la_unidad_cosechada = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    # Sin rango específico indicado en Excel
    estado_primario_de_la_cosecha = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    afectacion_en_la_produccion = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    # Ventas
    cantidad_vendida = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    nombre_de_la_unidad_de_venta = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    equivalencia_en_libras_de_la_unidad_vendida = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    estado_primario_de_la_venta = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    venta_mercado_nacional = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    venta_mercado_internacional = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    venta_destino_centro_de_acopio = models.BooleanField(verbose_name='Venta destino centro de acopio', default=partial(get_valor_default, campo=models.BooleanField))

    # Destino de la Producción
    autoconsumo = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    almacenamiento = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    desperdicio = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    alimento_para_animales = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    semilla = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    otro_destino = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    # Riego y Drenaje
    sistema_de_drenaje = models.BooleanField(verbose_name='Sistema de drenaje', default=partial(get_valor_default, campo=models.BooleanField))
    porcentaje_que_cubre_el_sistema_de_drenaje = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    uso_de_riego = models.BooleanField(verbose_name='Uso de riego', default=partial(get_valor_default, campo=models.BooleanField))
    superficie_regada_hectareas = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    riego_surcos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    riego_aspersion = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    riego_microaspersion = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    riego_goteo = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    riego_nebulizacion = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    riego_otro = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    # Uso de Fertilizantes
    uso_de_fertilizantes = models.BooleanField(verbose_name='Uso de fertilizantes', default=partial(get_valor_default, campo=models.BooleanField))
    
    # Orgánicos
    uso_de_fertilizantes_organicos = models.BooleanField(verbose_name='Uso de fertilizantes organicos', default=partial(get_valor_default, campo=models.BooleanField))
    cantidad_de_fertilizante_organico_estiercoles = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    unidad_de_medida_estiercoles = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    cantidad_de_fertilizante_organico_fermentados = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    unidad_de_medida_fermentados = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    cantidad_de_fertilizante_organico_liquidos = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    unidad_de_medida_liquidos = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    
    # Químicos
    uso_de_fertilizantes_quimicos = models.BooleanField(verbose_name='Uso de fertilizantes quimicos', default=partial(get_valor_default, campo=models.BooleanField))
    cantidad_de_fertilizante_quimicos_npk = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    unidad_de_medida_quimicos_npk = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    cantidad_de_fertilizante_quimicos_nitrogenado = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    unidad_de_medida_quimicos_nitrogenado = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    cantidad_de_fertilizante_quimicos_fosfatado = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    unidad_de_medida_quimicos_fosfatado = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    cantidad_de_fertilizante_quimicos_potasico = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    unidas_de_medida_quimicos_potasico = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    # Uso de Plaguicidas
    uso_de_plaguicidas = models.BooleanField(verbose_name='Uso de plaguicidas', default=partial(get_valor_default, campo=models.BooleanField))
    uso_de_plaguicidas_organicos = models.BooleanField(verbose_name='Uso de plaguicidas organicos', default=partial(get_valor_default, campo=models.BooleanField))
    cantidad_de_plaguicida_organico = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    unidas_de_medida_plaguicida_organico = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    
    # Plaguicidas Químicos
    uso_de_plaguicidas_quimicos = models.BooleanField(verbose_name='Uso de plaguicidas quimicos', default=partial(get_valor_default, campo=models.BooleanField))
    cantidad_de_plaguicida_quimicos_herbicida = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    unidad_de_medida_quimicos_herbicida = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    color_de_la_etiqueta_herbicida = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    
    cantidad_de_plaguicida_quimicos_insecticida = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    unidad_de_medida_quimicos_insecticida = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    color_etiqueta_insecticida = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    
    cantidad_de_plaguicida_quimicos_fungicida = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    unidad_de_medida_quimicos_fungicida = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    color_de_la_etiqueta_fungicida = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    
    cantidad_de_plaguicida_quimicos_otros = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    unidad_de_medida_quimicos_otros = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    color_de_la_etiqueta_otros = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    # Trabajadores
    trabajadores_ocasionales_contratados = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    trabajadores_familiares = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    # Datos Generales (Publicación)
    clave_de_cultivo_publicacion = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    sierra = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    costa = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    amazonia = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    zona_no_delimitada = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    total_nacional = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    produccion_toneladas_metricas = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    ventas_toneladas_metricas = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    # Detalle de Pérdidas de Superficie
    superficie_total_perdida = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    perdida_de_superficie_sequia = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    perdida_de_superficie_helada = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    perdida_de_superficie_plagas = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    perdida_de_superficie_enfermedades = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    perdida_de_superficie_inundacion = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    perdida_de_superficie_otra = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    # Detalle por Edad
    edad_de_la_superficie = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    superficie_con_edad_menor_a_10_anos = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    superficie_con_edad_de_10_a_20_anos = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    superficie_con_edad_mayor_a_20_anos = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    # Tipo de Semillas
    superficie_semilla_comun = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    superficie_semilla_mejorada = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    superficie_semilla_hibrida_nacional = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    superficie_semilla_hibrida_internacional = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    # Detalles de Tratamiento
    superficie_con_riego = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    superficie_con_fertilizantes = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    superficie_con_fitosanitarios = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    condicion_de_cultivo_publicacion = models.CharField(max_length=255, verbose_name='Condicion de cultivo (publicacion)', default=partial(get_valor_default, campo=models.CharField))

    # Variables Estadísticas
    factor_de_expansion = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    # 2016-2017: nueva clave técnica asignada al cultivo.
    nueva_clave_de_cultivo = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    # 2016-2022: factores utilizados para convertir la producción.
    factor_de_conversion_fresco = models.DecimalField(max_digits=4, decimal_places=2, default=partial(get_valor_default, campo=models.DecimalField))
    factor_de_conversion_seco = models.DecimalField(max_digits=4, decimal_places=2, default=partial(get_valor_default, campo=models.DecimalField))

    # 2017-2018: labores realizadas sobre el cultivo.
    # Los CSV utilizan los códigos 1 y 2, por lo que se conservan como enteros.
    control_de_maleza = models.BooleanField(default=partial(get_valor_default, campo=models.BooleanField))
    poda = models.BooleanField(default=partial(get_valor_default, campo=models.BooleanField))
    polinizacion = models.BooleanField(default=partial(get_valor_default, campo=models.BooleanField))
    proteccion_del_fruto = models.BooleanField(default=partial(get_valor_default, campo=models.BooleanField))

    # 2018-2021: protección o asistencia agrícola.
    # Los CSV utilizan los códigos 1 y 2.
    seguro_agricola = models.BooleanField(default=partial(get_valor_default, campo=models.BooleanField))
    kit_agricola_mag = models.BooleanField(default=partial(get_valor_default, campo=models.BooleanField))

    # 2019: valor asociado al seguro agrícola.
    valor_del_seguro_agricola = models.DecimalField(max_digits=12, decimal_places=2, default=partial(get_valor_default, campo=models.DecimalField))

    # 2019: compra de semillas.
    cantidad_comprada_de_semilla = models.DecimalField(max_digits=12, decimal_places=2, default=partial(get_valor_default, campo=models.DecimalField))
    unidad_de_medida_semilla_comprada = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    coste_por_unidad_de_semilla = models.DecimalField(max_digits=12, decimal_places=2, default=partial(get_valor_default, campo=models.DecimalField))

    # 2019 y 2024: precio medio de la unidad vendida.
    precio_promedio_unidad = models.DecimalField(max_digits=12, decimal_places=2, default=partial(get_valor_default, campo=models.DecimalField))

    # 2020: observaciones de otros cultivos permanentes.
    observaciones_otros_cultivos = models.TextField(default=partial(get_valor_default, campo=models.TextField))

    # 2023: códigos del tipo concreto de abono utilizado.
    tipo_de_abono_organico_solido = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    tipo_de_abono_organico_liquido = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    tipo_de_abono_quimico_npk = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    tipo_de_abono_quimico_nitrogenado = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    tipo_de_abono_quimico_fosfatado = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    tipo_de_abono_quimico_potasico = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    # 2024: desglose de trabajadores contratados por sexo.
    trabajadores_contratados_hombres = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    trabajadores_contratados_mujeres = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    tipo_fertilizante_organico_estiercoles = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    descripcion_fertilizante_organico_estiercoles = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    tipo_fertilizante_organico_fermentados = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    descripcion_fertilizante_organico_fermentados = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    tipo_fertilizante_organico_liquidos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    descripcion_fertilizante_organico_liquidos = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    cantidad_plaguicida_organico_litros = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    cantidad_plaguicida_organico_kilos = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    cantidad_fertilizante_estiercoles_producido_finca = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    cantidad_fertilizante_estiercoles_comprado = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    cantidad_fertilizante_fermentado_producido_finca = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    cantidad_fertilizante_fermentado_comprado = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    cantidad_fertilizante_liquido_producido_finca = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    cantidad_fertilizante_liquido_comprado = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    cantidad_plaguicida_organico_producido_finca = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    cantidad_plaguicida_organico_comprado = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    precio_compra_fertilizante_organico_liquido = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    superficie_plantada_hectareas_calculada = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    def get_atributos_incoherentes():
        return ["total_nacional"]
    
    def get_lista_alias():
        config = Diccionarios.objects.get(modelo="CultivoPermanente")
        return config.campos

class CultivoTransitorio(models.Model):
    identificador = models.ForeignKey(Identificador, null=False, on_delete=models.DO_NOTHING, default=partial(get_valor_default, campo=models.ForeignKey))
    anyo = models.IntegerField(verbose_name='Año', default=partial(get_valor_default, campo=models.IntegerField))

# Datos generales del cultivo
    numero_de_linea = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    # El CSV contiene nombres de cultivos, no códigos numéricos
    clave_de_cultivo_campo = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    numero_de_terreno = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    condicion_de_cultivo_campo = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    orden_de_asociamiento = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    preparacion_de_suelo = models.BooleanField(verbose_name='Preparación de suelo', default=partial(get_valor_default, campo=models.BooleanField))

    semillas_de_mas_uso_campo = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    # Fechas de siembra y cosecha
    mes_de_siembra = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    ano_de_siembra = models.IntegerField(verbose_name='Año de Siembra', default=partial(get_valor_default, campo=models.IntegerField))

    mes_de_cosecha = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    # Superficies
    superficie_plantada_hectareas = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    superficie_cosechada_hectareas = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    razon_de_perdida_de_superficie_campo = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    # Cosecha y afectación
    cantidad_cosechada = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    nombre_de_la_unidad_de_cosecha = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    equivalencia_en_libras_de_la_unidad_cosechada = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    estado_primario_de_la_cosecha = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    afectacion_en_la_produccion = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    # Ventas
    cantidad_vendida = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    nombre_de_la_unidad_de_venta = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    equivalencia_en_libras_de_la_unidad_vendida = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    estado_primario_de_la_venta = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    venta_mercado_nacional = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    venta_mercado_internacional = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    venta_destino_centro_de_acopio = models.BooleanField(verbose_name='Venta destinada a un centro de acopio', default=partial(get_valor_default, campo=models.BooleanField))

    # Otros destinos de la producción
    autoconsumo = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    almacenamiento = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    desperdicio = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    alimento_para_animales = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    semilla = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    otro_destino = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    # Riego, drenaje y preparación del suelo
    sistema_de_drenaje = models.BooleanField(verbose_name='Sistema de drenaje', default=partial(get_valor_default, campo=models.BooleanField))

    porcentaje_que_cubre_el_sistema_de_drenaje = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    preparacion_del_suelo_utilizada = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    uso_de_riego = models.BooleanField(verbose_name='Uso de riego', default=partial(get_valor_default, campo=models.BooleanField))

    superficie_regada_hectareas = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    riego_surcos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    riego_aspersion = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    riego_microaspersion = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    riego_goteo = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    riego_nebulizacion = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    riego_otro = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    # Fertilizantes
    uso_de_fertilizantes = models.BooleanField(verbose_name='Uso de fertilizantes', default=partial(get_valor_default, campo=models.BooleanField))

    uso_de_fertilizantes_organicos = models.BooleanField(verbose_name='Uso de fertilizantes orgánicos', default=partial(get_valor_default, campo=models.BooleanField))

    # Fertilizantes orgánicos
    cantidad_de_fertilizante_organico_estiercoles = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    unidad_de_medida_estiercoles = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    cantidad_de_fertilizante_organico_fermentados = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    unidad_de_medida_fermentados = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    cantidad_de_fertilizante_organico_liquidos = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    unidad_de_medida_liquidos = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    # Fertilizantes químicos
    uso_de_fertilizantes_quimicos = models.BooleanField(verbose_name='Uso de fertilizantes químicos', default=partial(get_valor_default, campo=models.BooleanField))

    cantidad_de_fertilizante_quimicos_npk = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    unidad_de_medida_quimicos_npk = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    cantidad_de_fertilizante_quimicos_nitrogenado = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    unidad_de_medida_quimicos_nitrogenado = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    cantidad_de_fertilizante_quimicos_fosfatado = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    unidad_de_medida_quimicos_fosfatado = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    cantidad_de_fertilizante_quimicos_potasico = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    unidad_de_medida_quimicos_potasico = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    # Plaguicidas
    uso_de_plaguicidas = models.BooleanField(verbose_name='Uso de plaguicidas', default=partial(get_valor_default, campo=models.BooleanField))

    uso_de_plaguicidas_organicos = models.BooleanField(verbose_name='Uso de plaguicidas orgánicos', default=partial(get_valor_default, campo=models.BooleanField))

    cantidad_de_plaguicida_organico = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    unidad_de_medida_plaguicida_organico = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    # Plaguicidas químicos
    uso_de_plaguicidas_quimicos = models.BooleanField(verbose_name='Uso de plaguicidas químicos', default=partial(get_valor_default, campo=models.BooleanField))

    cantidad_de_plaguicida_quimicos_herbicida = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    unidad_de_medida_quimicos_herbicida = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    color_de_la_etiqueta_herbicida = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    cantidad_de_plaguicida_quimicos_insecticida = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    unidad_de_medida_quimicos_insecticida = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    color_etiqueta_insecticida = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    cantidad_de_plaguicida_quimicos_fungicida = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    unidad_de_medida_quimicos_fungicida = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    color_de_la_etiqueta_fungicida = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    cantidad_de_plaguicida_quimicos_otros = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    unidad_de_medida_quimicos_otros = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    color_de_la_etiqueta_otros = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    # Trabajadores
    trabajadores_ocasionales_contratados = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    trabajadores_familiares = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    # Intención de siembra
    piensa_sembrar_el_proximo_cuatrimestre = models.BooleanField(verbose_name='Piensa sembrar el próximo cuatrimestre', default=partial(get_valor_default, campo=models.BooleanField))

    superficie_intencion_siembra = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    superficie_intencion_siembra_hectareas = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    mes_intencion_siembra = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    condicion_cultivo_interna = models.BooleanField(verbose_name='Condición de cultivo interna', default=partial(get_valor_default, campo=models.BooleanField))

    cultivo_intencion_siembra_1 = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    cultivo_intencion_siembra_2 = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    # Datos generales de publicación
    produccion_toneladas_metricas = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    clave_de_cultivo_publicacion = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    # Clasificación por región
    sierra = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    costa = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    amazonia = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    zona_no_delimitada = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    total_nacional = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    # Detalle de pérdidas de superficie
    superficie_total_perdida = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    perdida_de_superficie_sequia = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    perdida_de_superficie_helada = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    perdida_de_superficie_plagas = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    perdida_de_superficie_enfermedades = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    perdida_de_superficie_inundacion = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    perdida_de_superficie_otra = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    # Tipo de semillas
    superficie_semilla_comun = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    superficie_semilla_mejorada = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    superficie_semilla_certificada = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    superficie_semilla_hibrida_nacional = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    superficie_semilla_hibrida_internacional = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    # Superficies tratadas
    superficie_con_riego = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    superficie_con_fertilizantes = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    superficie_con_fitosanitarios = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    ventas_toneladas_metricas = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    condicion_de_cultivo_publicacion = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    # Variables estadísticas
    factor_de_expansion = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    tipo_fertilizante_organico_estiercoles = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    descripcion_fertilizante_organico_estiercoles = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    tipo_fertilizante_organico_fermentados = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    descripcion_fertilizante_organico_fermentados = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    tipo_fertilizante_organico_liquidos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    descripcion_fertilizante_organico_liquidos = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    cantidad_plaguicida_organico_litros = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    cantidad_plaguicida_organico_kilos = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    cantidad_fertilizante_estiercoles_producido_finca = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    cantidad_fertilizante_estiercoles_comprado = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    cantidad_fertilizante_fermentado_producido_finca = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    cantidad_fertilizante_fermentado_comprado = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    cantidad_fertilizante_liquido_producido_finca = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    cantidad_fertilizante_liquido_comprado = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    cantidad_plaguicida_organico_producido_finca = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    cantidad_plaguicida_organico_comprado = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    rotacion_de_cultivo = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    superficie_plantada_declarada = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    superficie_cosechada_declarada = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    superficie_regada_declarada = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    factor_de_conversion_fresco = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    factor_de_conversion_seco = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    deshierbe = models.BooleanField(default=partial(get_valor_default, campo=models.BooleanField))
    aporque = models.BooleanField(default=partial(get_valor_default, campo=models.BooleanField))
    tutoreo = models.BooleanField(default=partial(get_valor_default, campo=models.BooleanField))
    nueva_clave_de_cultivo = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    porcentaje_semilla_anterior = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    cantidad_comprada_de_semilla = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    unidad_de_medida_semilla_comprada = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    coste_por_unidad_de_semilla = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    precio_promedio_unidad = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    seguro_agricola = models.BooleanField(default=partial(get_valor_default, campo=models.BooleanField))
    kit_agricola_mag = models.BooleanField(default=partial(get_valor_default, campo=models.BooleanField))
    destino_despues_cosecha = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    observaciones_preparacion_suelo = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    tipo_de_abono_organico_solido = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    tipo_de_abono_organico_liquido = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    tipo_de_abono_quimico_npk = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    tipo_de_abono_quimico_nitrogenado = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    tipo_de_abono_quimico_fosfatado = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    tipo_de_abono_quimico_potasico = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    trabajadores_contratados_hombres = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    trabajadores_contratados_mujeres = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    uso_de_riego_declarado = models.BooleanField(default=partial(get_valor_default, campo=models.BooleanField))
    ventas_toneladas_metricas_cultivo = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    superficie_perdida_cultivo = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    razon_de_perdida_de_superficie_recodificada = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    semillas_de_mas_uso_recodificadas = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    def get_atributos_incoherentes():
        return ["total_nacional"]
    
    def get_lista_alias():
        config = Diccionarios.objects.get(modelo="CultivoTransitorio")
        return config.campos

class Empleo(models.Model):
    identificador = models.ForeignKey(Identificador, null=False, on_delete=models.DO_NOTHING, default=partial(get_valor_default, campo=models.ForeignKey))
    anyo = models.IntegerField(verbose_name='Año', default=partial(get_valor_default, campo=models.IntegerField))
    # Superficie
    superficie_hectareas = models.FloatField(verbose_name='Superficie en hectáreas', default=partial(get_valor_default, campo=models.FloatField))

    # Trabajadores - Totales Generales
    total_trabajadores = models.IntegerField(verbose_name='Trabajadores Total', default=partial(get_valor_default, campo=models.IntegerField))
    total_hombres = models.IntegerField(verbose_name='Total Hombres', default=partial(get_valor_default, campo=models.IntegerField))
    total_mujeres = models.IntegerField(verbose_name='Total Mujeres', default=partial(get_valor_default, campo=models.IntegerField))

    # Categoría 1 de Trabajadores (Ej: Familiares / Socios / Sin remuneración)
    subtotal_categoria_1 = models.IntegerField(verbose_name='Subtotal Categoría de Persona productora y Familiares', default=partial(get_valor_default, campo=models.IntegerField))
    hombres_categoria_1 = models.IntegerField(verbose_name='Hombres Categoría de Persona productora y Familiares', default=partial(get_valor_default, campo=models.IntegerField))
    mujeres_categoria_1 = models.IntegerField(verbose_name='Mujeres Categoría de Persona productora y Familiares', default=partial(get_valor_default, campo=models.IntegerField))

    # Categoría 2 de Trabajadores (Ej: Permanentes Remunerados)
    subtotal_categoria_2 = models.IntegerField(verbose_name='Subtotal Categoría Remunerados Permanentes', default=partial(get_valor_default, campo=models.IntegerField))
    hombres_categoria_2 = models.IntegerField(verbose_name='Hombres Categoría Remunerados Permanentes', default=partial(get_valor_default, campo=models.IntegerField))
    mujeres_categoria_2 = models.IntegerField(verbose_name='Mujeres Categoría Remunerados Permanentes', default=partial(get_valor_default, campo=models.IntegerField))

    # Categoría 3 de Trabajadores (Ej: Ocasionales / Temporales)
    subtotal_categoria_3 = models.IntegerField(verbose_name='Subtotal Categoría Remunerados Ocasionales', default=partial(get_valor_default, campo=models.IntegerField))
    hombres_categoria_3 = models.IntegerField(verbose_name='Hombres Categoría Remunerados Ocasionales', default=partial(get_valor_default, campo=models.IntegerField))
    mujeres_categoria_3 = models.IntegerField(verbose_name='Mujeres Categoría Remunerados Ocasionales', default=partial(get_valor_default, campo=models.IntegerField))

    # Variables de Región
    sierra = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    costa = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    amazonia = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    zona_no_delimitada = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    
    # Totales y Estadísticas
    total_nacional = models.CharField(max_length=255, verbose_name='Total Nacional', default=partial(get_valor_default, campo=models.CharField))
    factor_expansion = models.FloatField(verbose_name='Factor de expansión', default=partial(get_valor_default, campo=models.FloatField))

    superficie_declarada = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    superficie_cuestionario = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    trabajadores_afiliados = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    def get_atributos_incoherentes():
        return ["total_nacional"]
    
    def get_lista_alias():
        config = Diccionarios.objects.get(modelo="Empleo")
        return config.campos

class FlorPermanente(models.Model):
    identificador = models.ForeignKey(Identificador, null=False, on_delete=models.DO_NOTHING, default=partial(get_valor_default, campo=models.ForeignKey))
    anyo = models.IntegerField(verbose_name='Año', default=partial(get_valor_default, campo=models.IntegerField))
    # Información Básica de la Flor / Cultivo
    numero_de_linea = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    clave_de_cultivo_campo = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    numero_de_terreno = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    condicion_de_cultivo_campo = models.CharField(max_length=255, verbose_name='Condición de cultivo campo', default=partial(get_valor_default, campo=models.CharField))
    edad_de_la_plantacion = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    
    # Superficies (en Hectáreas)
    superficie_sembrada_hectareas = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    superficie_cosechada_hectareas = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    # Datos de Producción / Plantas
    numero_total_de_plantas = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    numero_de_tallos_cortados = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    unidad_de_embalaje = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    numero_total_de_unidades_de_embalaje_vendidas = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    tallos_por_unidad_de_embalaje = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    # Ventas de Mercado
    ventas_mercado_nacional = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    ventas_mercado_internacional = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    # Prácticas Culturales (Booleanos convertidos del rango 1-2)
    preparacion_suelo = models.BooleanField(verbose_name='Preparación suelo ', default=partial(get_valor_default, campo=models.BooleanField))
    poda = models.BooleanField(verbose_name='Poda', default=partial(get_valor_default, campo=models.BooleanField))
    tutoreo = models.BooleanField(verbose_name='Tutoreo', default=partial(get_valor_default, campo=models.BooleanField))
    despunte = models.BooleanField(verbose_name='Despunte', default=partial(get_valor_default, campo=models.BooleanField))
    
    # Riego
    uso_de_riego = models.BooleanField(verbose_name='Uso de riego', default=partial(get_valor_default, campo=models.BooleanField))
    superficie_regada_hectareas = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    riego_surcos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    riego_aspersion = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    riego_microaspersion = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    riego_goteo = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    riego_nebulizacion = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    riego_otro = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    observaciones_metodo_riego = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    # Fertilizantes
    uso_de_fertilizantes = models.BooleanField(verbose_name='Uso de fertilizantes', default=partial(get_valor_default, campo=models.BooleanField))
    uso_de_fertilizantes_organicos = models.BooleanField(verbose_name='Uso de fertilizantes orgánicos', default=partial(get_valor_default, campo=models.BooleanField))
    
    cantidad_de_fertilizante_organico_estiercoles = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    unidad_de_medida_estiercoles = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    cantidad_de_fertilizante_organico_fermentados = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    unidad_de_medida_fermentados = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    cantidad_de_fertilizante_organico_liquidos = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    unidad_de_medida_liquidos = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    
    uso_de_fertilizantes_quimicos = models.BooleanField(verbose_name='Uso de fertilizantes químicos', default=partial(get_valor_default, campo=models.BooleanField))
    
    cantidad_de_fertilizante_quimicos_npk = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    unidad_de_medida_quimicos_npk = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    cantidad_de_fertilizante_quimicos_nitrogenado = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    unidad_de_medida_quimicos_nitrogenado = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    cantidad_de_fertilizante_quimicos_fosfatado = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    unidad_de_medida_quimicos_fosfatado = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    cantidad_de_fertilizante_quimicos_potasico = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    unidas_de_medida_quimicos_potasico = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    # Plaguicidas
    uso_de_plaguicidas = models.BooleanField(verbose_name='Uso de plaguicidas', default=partial(get_valor_default, campo=models.BooleanField))
    uso_de_plaguicidas_organicos = models.BooleanField(verbose_name='Uso de plaguicidas orgánicos', default=partial(get_valor_default, campo=models.BooleanField))
    
    cantidad_de_plaguicida_organico = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    unidas_de_medida_plaguicida_organico = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    
    uso_de_plaguicidas_quimicos = models.BooleanField(verbose_name='Uso de plaguicidas químicos', default=partial(get_valor_default, campo=models.BooleanField))
    
    cantidad_de_plaguicida_quimicos_herbicida = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    unidad_de_medida_quimicos_herbicida = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    color_de_la_etiqueta_herbicida = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    
    cantidad_de_plaguicida_quimicos_insecticida = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    unidad_de_medida_quimicos_insecticida = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    color_de_la_etiqueta_insecticida = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    
    cantidad_de_plaguicida_quimicos_fungicida = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    unidad_de_medida_quimicos_fungicida = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    color_de_la_etiqueta_fungicida = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    
    cantidad_de_plaguicida_quimicos_otros = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    unidad_de_medida_quimicos_otros = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    color_de_la_etiqueta_otros = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    # Trabajadores
    trabajadores_ocasionales_contratados = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    trabajadores_familiares = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    # Datos Generales (Publicación)
    clave_de_cultivo_publicacion = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    
    # Detalle de Ventas (Variables derivadas, sin rango establecido)
    ventas_full_tabaco = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    ventas_tabaco = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    ventas_bonche = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    ventas_bouquet = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    
    # Variables Estadísticas
    total_nacional = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    factor_de_expansion = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    tipo_fertilizante_organico_estiercoles = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    descripcion_fertilizante_organico_estiercoles = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    tipo_fertilizante_organico_fermentados = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    descripcion_fertilizante_organico_fermentados = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    tipo_fertilizante_organico_liquidos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    descripcion_fertilizante_organico_liquidos = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    cantidad_plaguicida_organico_litros = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    cantidad_plaguicida_organico_kilos = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    cantidad_fertilizante_estiercoles_producido_finca = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    cantidad_fertilizante_estiercoles_comprado = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    cantidad_fertilizante_fermentado_producido_finca = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    cantidad_fertilizante_fermentado_comprado = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    cantidad_fertilizante_liquido_producido_finca = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    cantidad_fertilizante_liquido_comprado = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    cantidad_plaguicida_organico_producido_finca = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    cantidad_plaguicida_organico_comprado = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    tipo_de_abono_organico_solido = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    tipo_de_abono_organico_liquido = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    tipo_de_abono_quimico_npk = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    tipo_de_abono_quimico_nitrogenado = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    tipo_de_abono_quimico_fosfatado = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    tipo_de_abono_quimico_potasico = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    trabajadores_contratados_hombres = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    trabajadores_contratados_mujeres = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    superficie_sembrada_declarada = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    superficie_cosechada_declarada = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    superficie_regada_declarada = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    control_de_maleza = models.BooleanField(default=partial(get_valor_default, campo=models.BooleanField))
    precio_compra_fertilizante_quimico = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    uso_de_riego_declarado = models.BooleanField(default=partial(get_valor_default, campo=models.BooleanField))

    def get_atributos_incoherentes():
        return ["total_nacional"]
    def get_lista_alias():
        config = Diccionarios.objects.get(modelo="FlorPermanente")
        return config.campos

class FlorTransitoria(models.Model):
    identificador = models.ForeignKey(Identificador, null=False, on_delete=models.DO_NOTHING, default=partial(get_valor_default, campo=models.ForeignKey))
    anyo = models.IntegerField(verbose_name='Año', default=partial(get_valor_default, campo=models.IntegerField))
    # Datos generales del cultivo / flor
    numero_de_linea = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    # El CSV contiene nombres como "ANÉMONA" o "RANÚNCULOS"
    clave_de_cultivo_campo = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    numero_de_terreno = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    # Contiene "BAJO INVERNADERO" y "CAMPO ABIERTO"
    condicion_de_cultivo_campo = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    # Fechas
    fecha_de_siembra_mes = models.CharField(max_length=255, verbose_name='Mes de siembra', default=partial(get_valor_default, campo=models.CharField))

    fecha_de_siembra_ano = models.IntegerField(verbose_name='Año de siembra', default=partial(get_valor_default, campo=models.IntegerField))

    mes_de_cosecha = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    # Superficies
    superficie_sembrada_hectareas = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    superficie_cosechada_hectareas = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    # Producción y plantas
    numero_total_de_plantas = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    numero_de_tallos_cortados = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    # Contiene FULL TABACO, TABACO, BONCHE y BOUQUET
    unidad_de_embalaje = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    numero_total_de_unidades_de_embalaje_vendidas = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    tallos_por_unidad_de_embalaje = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    # Ventas
    ventas_mercado_nacional = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    ventas_mercado_internacional = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    # Prácticas culturales
    preparacion_del_suelo = models.BooleanField(default=partial(get_valor_default, campo=models.BooleanField))
    poda = models.BooleanField(default=partial(get_valor_default, campo=models.BooleanField))
    tutoreo = models.BooleanField(default=partial(get_valor_default, campo=models.BooleanField))
    despunte = models.BooleanField(default=partial(get_valor_default, campo=models.BooleanField))

    # Riego
    uso_de_riego = models.BooleanField(default=partial(get_valor_default, campo=models.BooleanField))

    superficie_regada_hectareas = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    riego_surcos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    riego_aspersion = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    riego_microaspersion = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    riego_goteo = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    riego_nebulizacion = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    riego_otro = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    # Fertilizantes
    uso_de_fertilizantes = models.BooleanField(default=partial(get_valor_default, campo=models.BooleanField))

    uso_de_fertilizantes_organicos = models.BooleanField(default=partial(get_valor_default, campo=models.BooleanField))

    cantidad_de_fertilizante_organico_estiercoles = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    unidad_de_medida_estiercoles = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    cantidad_de_fertilizante_organico_fermentados = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    unidad_de_medida_fermentados = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    cantidad_de_fertilizante_organico_liquidos = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    unidad_de_medida_liquidos = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    uso_de_fertilizantes_quimicos = models.BooleanField(default=partial(get_valor_default, campo=models.BooleanField))

    cantidad_de_fertilizante_quimicos_npk = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    unidad_de_medida_quimicos_npk = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    cantidad_de_fertilizante_quimicos_nitrogenado = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    unidad_de_medida_quimicos_nitrogenado = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    cantidad_de_fertilizante_quimicos_fosfatado = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    unidad_de_medida_quimicos_fosfatado = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    cantidad_de_fertilizante_quimicos_potasico = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    unidad_de_medida_quimicos_potasico = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    # Plaguicidas
    uso_de_plaguicidas = models.BooleanField(default=partial(get_valor_default, campo=models.BooleanField))

    uso_de_plaguicidas_organicos = models.BooleanField(default=partial(get_valor_default, campo=models.BooleanField))

    cantidad_de_plaguicida_organico = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    unidad_de_medida_plaguicida_organico = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    uso_de_plaguicidas_quimicos = models.BooleanField(default=partial(get_valor_default, campo=models.BooleanField))

    cantidad_de_plaguicida_quimicos_herbicida = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    unidad_de_medida_quimicos_herbicida = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    color_de_la_etiqueta_herbicida = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    cantidad_de_plaguicida_quimicos_insecticida = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    unidad_de_medida_quimicos_insecticida = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    color_de_la_etiqueta_insecticida = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    cantidad_de_plaguicida_quimicos_fungicida = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    unidad_de_medida_quimicos_fungicida = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    color_de_la_etiqueta_fungicida = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    cantidad_de_plaguicida_quimicos_otros = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    unidad_de_medida_quimicos_otros = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    color_de_la_etiqueta_otros = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    # Trabajadores
    trabajadores_ocasionales_contratados = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    trabajadores_familiares = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    # Publicación
    # En el CSV también contiene nombres de cultivos
    clave_de_cultivo_publicacion = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    # Ventas derivadas
    ventas_full_tabaco = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    ventas_tabaco = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    ventas_bonche = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    ventas_bouquet = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    
    # Variables Estadísticas
    total_nacional = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    factor_de_expansion = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    tipo_fertilizante_organico_estiercoles = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    descripcion_fertilizante_organico_estiercoles = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    tipo_fertilizante_organico_fermentados = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    descripcion_fertilizante_organico_fermentados = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    tipo_fertilizante_organico_liquidos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    descripcion_fertilizante_organico_liquidos = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    cantidad_plaguicida_organico_litros = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    cantidad_plaguicida_organico_kilos = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    cantidad_fertilizante_estiercoles_producido_finca = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    cantidad_fertilizante_estiercoles_comprado = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    cantidad_fertilizante_fermentado_producido_finca = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    cantidad_fertilizante_fermentado_comprado = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    cantidad_fertilizante_liquido_producido_finca = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    cantidad_fertilizante_liquido_comprado = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    cantidad_plaguicida_organico_producido_finca = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    cantidad_plaguicida_organico_comprado = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    tipo_de_abono_organico_solido = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    tipo_de_abono_organico_liquido = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    tipo_de_abono_quimico_npk = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    tipo_de_abono_quimico_nitrogenado = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    tipo_de_abono_quimico_fosfatado = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    tipo_de_abono_quimico_potasico = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    trabajadores_contratados_hombres = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    trabajadores_contratados_mujeres = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    superficie_sembrada_declarada = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    superficie_cosechada_declarada = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    superficie_regada_declarada = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    uso_de_riego_declarado = models.BooleanField(default=partial(get_valor_default, campo=models.BooleanField))

    def get_atributos_incoherentes():
        return ["total_nacional"]
    
    def get_lista_alias():
        config = Diccionarios.objects.get(modelo="FlorTransitoria")
        return config.campos

class GanadoOvino(models.Model):
    identificador = models.ForeignKey(Identificador, null=False, on_delete=models.DO_NOTHING, default=partial(get_valor_default, campo=models.ForeignKey))
    anyo = models.IntegerField(verbose_name='Año', default=partial(get_valor_default, campo=models.IntegerField))
    superficie_hectareas = models.FloatField(verbose_name='Superficie en hectáreas', default=partial(get_valor_default, campo=models.FloatField))

    # Inventario de Ganado Ovino
    total_ganado = models.IntegerField(verbose_name='Total de ganado ovino', default=partial(get_valor_default, campo=models.IntegerField))
    ganado_menor_6_meses = models.IntegerField(verbose_name='Ganado de menos de 6 meses de edad', default=partial(get_valor_default, campo=models.IntegerField))
    ganado_mayor_6_meses = models.IntegerField(verbose_name='Ganado de 6 meses y más de edad', default=partial(get_valor_default, campo=models.IntegerField))

    # Clasificación por Región
    sierra = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    costa = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    amazonia = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    zona_no_delimitada = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    # Variables Estadísticas y Totales
    total_nacional = models.CharField(max_length=255, verbose_name='Total Nacional', default=partial(get_valor_default, campo=models.CharField))
    factor_expansion = models.FloatField(verbose_name='Factor de expansión', default=partial(get_valor_default, campo=models.FloatField))

    superficie_declarada = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    superficie_cuestionario = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    numero_cabezas_k1004 = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    vendio_ganado = models.BooleanField(default=partial(get_valor_default, campo=models.BooleanField))
    total_ganado_vendido = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    ganado_vendido_menor_6_meses = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    ganado_vendido_mayor_6_meses = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    total_anual_ganado = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    total_anual_ganado_menor_6_meses = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    total_anual_ganado_mayor_6_meses = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    def get_atributos_incoherentes():
        return ["total_nacional"]
    def get_lista_alias():
        config = Diccionarios.objects.get(modelo="GanadoOvino")
        return config.campos

class GanadoPorcino(models.Model):
    identificador = models.ForeignKey(Identificador, null=False, on_delete=models.DO_NOTHING, default=partial(get_valor_default, campo=models.ForeignKey))
    anyo = models.IntegerField(verbose_name='Año', default=partial(get_valor_default, campo=models.IntegerField))
    # Superficie
    superficie_hectareas = models.FloatField(verbose_name='Superficie en hectáreas', default=partial(get_valor_default, campo=models.FloatField))

    # Resumen Anual Ganado (Totales Anuales)
    total_anual_ganado = models.IntegerField(verbose_name='Total anual de ganado', default=partial(get_valor_default, campo=models.IntegerField))
    total_anual_ganado_menor_2_meses = models.IntegerField(verbose_name='Total anual de menos de 2 meses', default=partial(get_valor_default, campo=models.IntegerField))
    total_anual_ganado_mayor_2_meses = models.IntegerField(verbose_name='Total anual de 2 meses y más', default=partial(get_valor_default, campo=models.IntegerField))

    # Inventario Actual
    total_ganado_actual = models.IntegerField(verbose_name='Total ganado actual', default=partial(get_valor_default, campo=models.IntegerField))
    ganado_menor_2_meses = models.IntegerField(verbose_name='De menos de 2 meses', default=partial(get_valor_default, campo=models.IntegerField))
    ganado_mayor_2_meses = models.IntegerField(verbose_name='De 2 meses y más', default=partial(get_valor_default, campo=models.IntegerField))

    # Detalle por Raza
    total_ganado_por_raza = models.IntegerField(verbose_name='Total ganado por raza', default=partial(get_valor_default, campo=models.IntegerField))
    ganado_de_raza_pura = models.IntegerField(verbose_name='De raza pura', default=partial(get_valor_default, campo=models.IntegerField))
    ganado_mestizo = models.IntegerField(verbose_name='Mestizo', default=partial(get_valor_default, campo=models.IntegerField))
    ganado_criollo = models.IntegerField(verbose_name='Criollo', default=partial(get_valor_default, campo=models.IntegerField))

    # Reproducción
    total_ganado_destinado_reproduccion = models.IntegerField(verbose_name='Total destinado a reproducción', default=partial(get_valor_default, campo=models.IntegerField))
    machos_reproductores = models.IntegerField(verbose_name='Machos reproductores', default=partial(get_valor_default, campo=models.IntegerField))
    hembras_reproductoras = models.IntegerField(verbose_name='Hembras reproductoras', default=partial(get_valor_default, campo=models.IntegerField))
    forma_de_reproduccion = models.CharField(max_length=255, verbose_name='Forma de reproducción', default=partial(get_valor_default, campo=models.CharField))

    # Alimentación (Porcentajes)
    porcentaje_alimento_comun = models.IntegerField(verbose_name='Porcentaje alimento común', default=partial(get_valor_default, campo=models.IntegerField))
    porcentaje_sobrealimentacion = models.IntegerField(verbose_name='Porcentaje sobrealimentación', default=partial(get_valor_default, campo=models.IntegerField))
    porcentaje_desechos = models.IntegerField(verbose_name='Porcentaje desechos', default=partial(get_valor_default, campo=models.IntegerField))

    # Sanidad y Manejo
    aplico_vacuna = models.CharField(max_length=255, verbose_name='Aplicó vacuna', default=partial(get_valor_default, campo=models.CharField))
    entidad_que_vacuno = models.CharField(max_length=255, verbose_name='Entidad que vacunó', default=partial(get_valor_default, campo=models.CharField))
    es_plantel_porcino = models.CharField(max_length=255, verbose_name='Es plantel', default=partial(get_valor_default, campo=models.CharField))
    control_de_enfermedades = models.CharField(max_length=255, verbose_name='Control de enfermedades', default=partial(get_valor_default, campo=models.CharField))

    # Ventas
    total_ganado_vendido = models.IntegerField(verbose_name='Total ganado vendido', default=partial(get_valor_default, campo=models.IntegerField))

    # Clasificación por Región
    sierra = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    costa = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    amazonia = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    zona_no_delimitada = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    # Variables Estadísticas
    total_nacional = models.CharField(max_length=255, verbose_name='Total Nacional', default=partial(get_valor_default, campo=models.CharField))
    factor_de_expansion = models.FloatField(verbose_name='Factor de expansión', default=partial(get_valor_default, campo=models.FloatField))

    superficie_declarada = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    superficie_cuestionario = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    numero_cabezas_k906 = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    tipo_crianza = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    numero_cabezas_vendidas = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    ganado_vendido_menor_2_meses = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    ganado_vendido_mayor_2_meses = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    destino_ganado_vendido = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    factor_expansion_anual = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    def get_lista_alias():
        config = Diccionarios.objects.get(modelo="GanadoPorcino")
        return config.campos

    def get_atributos_incoherentes():
        return ["total_nacional"]
    
class GanadoVacuno(models.Model):
    identificador = models.ForeignKey(Identificador, null=False, on_delete=models.DO_NOTHING, default=partial(get_valor_default, campo=models.ForeignKey))
    anyo = models.IntegerField(verbose_name='Año', default=partial(get_valor_default, campo=models.IntegerField))
    # Superficie
    superficie_hectareas = models.FloatField(verbose_name='Superficie en hectáreas', default=partial(get_valor_default, campo=models.FloatField))
    superficie_crianza_ganado_hectareas = models.FloatField(verbose_name='Superficie de crianza para el ganado (hectáreas)', default=partial(get_valor_default, campo=models.FloatField))

    # Dinámica Anual (Totales al año)
    terneros_machos_y_hembras = models.IntegerField(verbose_name='Número de terneros machos y hembras', default=partial(get_valor_default, campo=models.IntegerField))
    total_machos_al_ano = models.IntegerField(verbose_name='Total de machos al año', default=partial(get_valor_default, campo=models.IntegerField))
    total_terneros_al_ano = models.IntegerField(verbose_name='Total de terneros al año', default=partial(get_valor_default, campo=models.IntegerField))
    total_toretes_al_ano = models.IntegerField(verbose_name='Total de toretes al año', default=partial(get_valor_default, campo=models.IntegerField))
    total_toros_al_ano = models.IntegerField(verbose_name='Total de toros al año', default=partial(get_valor_default, campo=models.IntegerField))
    total_hembras_al_ano = models.IntegerField(verbose_name='Total de hembras al año', default=partial(get_valor_default, campo=models.IntegerField))
    total_terneras_al_ano = models.IntegerField(verbose_name='Total de terneras al año', default=partial(get_valor_default, campo=models.IntegerField))
    total_vaconas_al_ano = models.IntegerField(verbose_name='Total de vaconas al año', default=partial(get_valor_default, campo=models.IntegerField))
    total_vacas_al_ano = models.IntegerField(verbose_name='Total de vacas al año', default=partial(get_valor_default, campo=models.IntegerField))

    # Inventario Actual
    inventario_machos_y_hembras = models.IntegerField(verbose_name='Machos y hembras (Actual)', default=partial(get_valor_default, campo=models.IntegerField))
    inventario_total_machos = models.IntegerField(verbose_name='Machos (Actual)', default=partial(get_valor_default, campo=models.IntegerField))
    inventario_terneros = models.IntegerField(verbose_name='Terneros (Actual)', default=partial(get_valor_default, campo=models.IntegerField))
    inventario_toretes = models.IntegerField(verbose_name='Toretes (Actual)', default=partial(get_valor_default, campo=models.IntegerField))
    inventario_toros = models.IntegerField(verbose_name='Toros (Actual)', default=partial(get_valor_default, campo=models.IntegerField))
    inventario_total_hembras = models.IntegerField(verbose_name='Hembras (Actual)', default=partial(get_valor_default, campo=models.IntegerField))
    inventario_terneras = models.IntegerField(verbose_name='Terneras (Actual)', default=partial(get_valor_default, campo=models.IntegerField))
    inventario_vaconas = models.IntegerField(verbose_name='Vaconas (Actual)', default=partial(get_valor_default, campo=models.IntegerField))
    inventario_vacas = models.IntegerField(verbose_name='Vacas (Actual)', default=partial(get_valor_default, campo=models.IntegerField))
    total_ganado = models.IntegerField(verbose_name='Total ganado', default=partial(get_valor_default, campo=models.IntegerField))

    # Propiedad y Propósito del Ganado
    total_ganado_propio = models.IntegerField(verbose_name='Total ganado propio', default=partial(get_valor_default, campo=models.IntegerField))
    ganado_propio_leche = models.IntegerField(verbose_name='Ganado propio leche', default=partial(get_valor_default, campo=models.IntegerField))
    ganado_propio_carne = models.IntegerField(verbose_name='Ganado propio carne', default=partial(get_valor_default, campo=models.IntegerField))
    ganado_propio_doble_proposito = models.IntegerField(verbose_name='Ganado propio doble propósito', default=partial(get_valor_default, campo=models.IntegerField))

    total_ganado_ajeno = models.IntegerField(verbose_name='Total ganado ajeno', default=partial(get_valor_default, campo=models.IntegerField))
    ganado_ajeno_leche = models.IntegerField(verbose_name='Ganado ajeno leche', default=partial(get_valor_default, campo=models.IntegerField))
    ganado_ajeno_carne = models.IntegerField(verbose_name='Ganado ajeno carne', default=partial(get_valor_default, campo=models.IntegerField))
    ganado_ajeno_doble_proposito = models.IntegerField(verbose_name='Ganado ajeno doble propósito', default=partial(get_valor_default, campo=models.IntegerField))
    ganado_ajeno_no_sabe = models.IntegerField(verbose_name='Ganado ajeno no sabe', default=partial(get_valor_default, campo=models.IntegerField))

    # Detalle por Raza
    total_machos_hembras_raza = models.IntegerField(verbose_name='Machos y hembras por raza', default=partial(get_valor_default, campo=models.IntegerField))
    ganado_brown_swiss = models.IntegerField(verbose_name='Ganado brown swiss', default=partial(get_valor_default, campo=models.IntegerField))
    ganado_brahman = models.IntegerField(verbose_name='Ganado brahmán', default=partial(get_valor_default, campo=models.IntegerField))
    ganado_holstein = models.IntegerField(verbose_name='Ganado holstein', default=partial(get_valor_default, campo=models.IntegerField))
    ganado_jersey = models.IntegerField(verbose_name='Ganado jersey', default=partial(get_valor_default, campo=models.IntegerField))
    ganado_girolando = models.IntegerField(verbose_name='Ganado girolando', default=partial(get_valor_default, campo=models.IntegerField))
    ganado_gyr = models.IntegerField(verbose_name='Ganado gyr', default=partial(get_valor_default, campo=models.IntegerField))
    ganado_charolains = models.IntegerField(verbose_name='Ganado charolains', default=partial(get_valor_default, campo=models.IntegerField))
    ganado_angus = models.IntegerField(verbose_name='Ganado angus', default=partial(get_valor_default, campo=models.IntegerField))
    ganado_mestizo = models.IntegerField(verbose_name='Ganado mestizo', default=partial(get_valor_default, campo=models.IntegerField))
    ganado_criollo = models.IntegerField(verbose_name='Ganado criollo', default=partial(get_valor_default, campo=models.IntegerField))
    ganado_otra_raza = models.IntegerField(verbose_name='Ganado otra raza', default=partial(get_valor_default, campo=models.IntegerField))

    # Sanidad y Manejo
    vacunacion_agrocalidad = models.CharField(max_length=255, verbose_name='Vacunación AGROCALIDAD', default=partial(get_valor_default, campo=models.CharField))
    ganado_vacunado = models.IntegerField(verbose_name='Ganado vacunado', default=partial(get_valor_default, campo=models.IntegerField))
    principal_enfermedad = models.CharField(max_length=255, verbose_name='Principal enfermedad', default=partial(get_valor_default, campo=models.CharField))
    ganado_enfermo = models.IntegerField(verbose_name='Ganado enfermo', default=partial(get_valor_default, campo=models.IntegerField))
    control_de_enfermedades = models.CharField(max_length=255, verbose_name='Control de enfermedades', default=partial(get_valor_default, campo=models.CharField))
    aplico_otra_vacuna = models.CharField(max_length=255, verbose_name='Aplicó otra vacuna', default=partial(get_valor_default, campo=models.CharField))
    entidad_que_vacuno = models.CharField(max_length=255, verbose_name='Entidad que vacunó', default=partial(get_valor_default, campo=models.CharField))
    
    # Servicios Veterinarios
    servicios_veterinarios_reproduccion = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    servicios_veterinarios_procedimientos_quirurgicos = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    servicios_veterinarios_medicina_preventiva_vacunas = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    servicios_veterinarios_medicina_preventiva_parasitos = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    servicios_veterinarios_aplicacion_hormonas = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    servicios_veterinarios_otro_tipo = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    servicios_veterinarios_otro_descripcion = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    # Alimentación (Porcentajes)
    alimentacion_pasto = models.IntegerField(verbose_name='Alimentación pasto', default=partial(get_valor_default, campo=models.IntegerField))
    alimentacion_sobrealimento = models.IntegerField(verbose_name='Alimentación sobrealimento', default=partial(get_valor_default, campo=models.IntegerField))

    # Reproducción Detalle
    ganado_destinado_a_la_reproduccion = models.IntegerField(verbose_name='Ganado destinado a la reproducción', default=partial(get_valor_default, campo=models.IntegerField))
    machos_destinados_a_la_reproduccion = models.IntegerField(verbose_name='Machos destinados a la reproducción', default=partial(get_valor_default, campo=models.IntegerField))
    hembras_destinadas_a_la_reproduccion = models.IntegerField(verbose_name='Hembras destinadas a la reproducción', default=partial(get_valor_default, campo=models.IntegerField))
    reproduccion_de_ganado = models.CharField(max_length=255, verbose_name='Reproducción de ganado', default=partial(get_valor_default, campo=models.CharField))
    forma_de_reproduccion_del_ganado = models.CharField(max_length=255, verbose_name='Forma de reproducción', default=partial(get_valor_default, campo=models.CharField))
    vacas_prenadas = models.IntegerField(verbose_name='Vacas preñadas', default=partial(get_valor_default, campo=models.IntegerField))

    # Ordeño y Producción de Leche
    ordeno_vacas = models.CharField(max_length=255, verbose_name='Ordeñó vacas', default=partial(get_valor_default, campo=models.CharField))
    vacas_ordenadas = models.IntegerField(verbose_name='Vacas ordeñadas', default=partial(get_valor_default, campo=models.IntegerField))
    vacas_ajenas_ordenadas = models.IntegerField(verbose_name='Vacas ajenas ordeñadas', default=partial(get_valor_default, campo=models.IntegerField))
    litros_de_leche_propio = models.IntegerField(verbose_name='Litros de leche propio', default=partial(get_valor_default, campo=models.IntegerField))
    litros_de_leche_ajeno = models.IntegerField(verbose_name='Litros de leche ajeno', default=partial(get_valor_default, campo=models.IntegerField))
    sistema_de_ordeno = models.CharField(max_length=255, verbose_name='Sistema de ordeño', default=partial(get_valor_default, campo=models.CharField))
    
    # Destino de la Leche
    venta_de_leche = models.IntegerField(verbose_name='Venta de leche', default=partial(get_valor_default, campo=models.IntegerField))
    destino_centro_de_acopio = models.CharField(max_length=255, verbose_name='Centro de acopio', default=partial(get_valor_default, campo=models.CharField))
    destino_a_la_industria = models.CharField(max_length=255, verbose_name='A la industria', default=partial(get_valor_default, campo=models.CharField))
    destino_otro = models.CharField(max_length=255, verbose_name='Otro', default=partial(get_valor_default, campo=models.CharField))
    consumo_de_leche = models.IntegerField(verbose_name='Consumo de leche', default=partial(get_valor_default, campo=models.IntegerField))
    alimentacion_al_balde = models.IntegerField(verbose_name='Alimentación al balde', default=partial(get_valor_default, campo=models.IntegerField))
    procesada_en_los_terrenos = models.IntegerField(verbose_name='Procesada en los terrenos', default=partial(get_valor_default, campo=models.IntegerField))
    perdida_o_desperdicio_de_leche = models.IntegerField(verbose_name='Pérdida o desperdicio de leche', default=partial(get_valor_default, campo=models.IntegerField))
    destinada_a_otros_fines = models.IntegerField(verbose_name='Destinada a otros fines', default=partial(get_valor_default, campo=models.IntegerField))
    venta_de_litro_de_leche = models.IntegerField(verbose_name='Venta de litro de leche', default=partial(get_valor_default, campo=models.IntegerField))

    # Clasificación por Región
    sierra = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    costa = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    amazonia = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    zona_no_delimitada = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    # Totales y Variables Estadísticas
    total_nacional = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    total_vacas_ordenadas = models.FloatField(verbose_name='Total vacas ordeñadas', default=partial(get_valor_default, campo=models.FloatField))
    total_litros_de_leche = models.FloatField(verbose_name='Total litros de leche', default=partial(get_valor_default, campo=models.FloatField))
    factor_de_expansion = models.FloatField(verbose_name='Factor de expansión', default=partial(get_valor_default, campo=models.FloatField))
    
    superficie_declarada = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    superficie_cuestionario = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    superficie_crianza_ganado_declarada = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    observaciones_otra_raza = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    def get_lista_alias():
        config = Diccionarios.objects.get(modelo="GanadoVacuno")
        return config.campos
    
    def get_atributos_incoherentes():
        return ["total_nacional"]

class MovimientoGanado(models.Model):
    identificador = models.ForeignKey(Identificador, null=False, on_delete=models.DO_NOTHING, default=partial(get_valor_default, campo=models.ForeignKey))
    anyo = models.IntegerField(verbose_name='Año', default=partial(get_valor_default, campo=models.IntegerField))
    # Movimiento por Tipo (Inventario/Altas/Bajas dependiendo del tipo de movimiento que defina la línea)
    machos_y_hembras = models.IntegerField(verbose_name='Machos y hembras', default=partial(get_valor_default, campo=models.IntegerField))
    terneros = models.IntegerField(verbose_name='Terneros', default=partial(get_valor_default, campo=models.IntegerField))
    toretes = models.IntegerField(verbose_name='Toretes', default=partial(get_valor_default, campo=models.IntegerField))
    toros = models.IntegerField(verbose_name='Toros', default=partial(get_valor_default, campo=models.IntegerField))
    terneras = models.IntegerField(verbose_name='Terneras', default=partial(get_valor_default, campo=models.IntegerField))
    vaconas = models.IntegerField(verbose_name='Vaconas', default=partial(get_valor_default, campo=models.IntegerField))
    vacas = models.IntegerField(verbose_name='Vacas', default=partial(get_valor_default, campo=models.IntegerField))

    # Clasificación por Región
    sierra = models.CharField(max_length=255, verbose_name='Sierra', default=partial(get_valor_default, campo=models.CharField))
    costa = models.CharField(max_length=255, verbose_name='Costa', default=partial(get_valor_default, campo=models.CharField))
    amazonia = models.CharField(max_length=255, verbose_name='Amazonía', default=partial(get_valor_default, campo=models.CharField))
    zona_no_delimitada = models.CharField(max_length=255, verbose_name='Zona no Delimitada', default=partial(get_valor_default, campo=models.CharField))
    
    # Totales y Estadísticas Agregadas
    total_nacional = models.CharField(max_length=255, verbose_name='Total Nacional', default=partial(get_valor_default, campo=models.CharField))
    
    total_nacidos_vivos = models.IntegerField(verbose_name='Total nacidos vivos', default=partial(get_valor_default, campo=models.IntegerField))
    subtotal_machos = models.IntegerField(verbose_name='Subtotal machos', default=partial(get_valor_default, campo=models.IntegerField))
    subtotal_hembras = models.IntegerField(verbose_name='Subtotal hembras', default=partial(get_valor_default, campo=models.IntegerField))
    total_de_machos_y_hembras = models.IntegerField(verbose_name='Total de machos y hembras', default=partial(get_valor_default, campo=models.IntegerField))
    
    # Variable Estadística
    factor_de_expansion = models.FloatField(verbose_name='Factor de expansión', default=partial(get_valor_default, campo=models.FloatField))
    
    numero_de_linea = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    superficie_hectareas = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    superficie_cuestionario = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    destino_ganado_vendido = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))

    def get_lista_alias():
        config = Diccionarios.objects.get(modelo="MovimientoGanado")
        return config.campos
    
    def get_atributos_incoherentes():
        return ["total_nacional"]

class OtraEspecie(models.Model):
    identificador = models.ForeignKey(Identificador, null=False, on_delete=models.DO_NOTHING, default=partial(get_valor_default, campo=models.ForeignKey))
    anyo = models.IntegerField(verbose_name='Año', default=partial(get_valor_default, campo=models.IntegerField))
    # Superficie
    superficie_hectareas = models.FloatField(verbose_name='Superficie en hectáreas', default=partial(get_valor_default, campo=models.FloatField))

    # Inventario de Otras Especies
    ganado_asnal = models.IntegerField(verbose_name='Ganado Asnal', default=partial(get_valor_default, campo=models.IntegerField))
    ganado_caballar = models.IntegerField(verbose_name='Ganado Caballar', default=partial(get_valor_default, campo=models.IntegerField))
    ganado_mular = models.IntegerField(verbose_name='Ganado Mular', default=partial(get_valor_default, campo=models.IntegerField))
    ganado_caprino = models.IntegerField(verbose_name='Ganado Caprino', default=partial(get_valor_default, campo=models.IntegerField))

    # Clasificación por Región
    sierra = models.CharField(max_length=255, verbose_name='Sierra', default=partial(get_valor_default, campo=models.CharField))
    costa = models.CharField(max_length=255, verbose_name='Costa', default=partial(get_valor_default, campo=models.CharField))
    amazonia = models.CharField(max_length=255, verbose_name='Amazonía', default=partial(get_valor_default, campo=models.CharField))
    zona_no_delimitada = models.CharField(max_length=255, verbose_name='Zona no delimitada', default=partial(get_valor_default, campo=models.CharField))

    # Totales y Variables Estadísticas
    total_nacional = models.CharField(max_length=255, verbose_name='Total Nacional', default=partial(get_valor_default, campo=models.CharField))
    factor_de_expansion = models.FloatField(verbose_name='Factor de expansión', default=partial(get_valor_default, campo=models.FloatField))

    superficie_declarada = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    superficie_cuestionario = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    def get_lista_alias():
        config = Diccionarios.objects.get(modelo="OtraEspecie")
        return config.campos
    
    def get_atributos_incoherentes():
        return ["total_nacional"]
    
class PastoCultivado(models.Model):
    identificador = models.ForeignKey(Identificador, null=False, on_delete=models.DO_NOTHING, default=partial(get_valor_default, campo=models.ForeignKey))
    anyo = models.IntegerField(verbose_name='Año', default=partial(get_valor_default, campo=models.IntegerField))
    # Detalles del Terreno y Cultivo
    numero_de_linea = models.CharField(max_length=255, verbose_name='Línea', default=partial(get_valor_default, campo=models.CharField))
    clave_de_cultivo_campo = models.CharField(max_length=255, verbose_name='Clave de cultivo_campo', default=partial(get_valor_default, campo=models.CharField))
    numero_de_terreno = models.CharField(max_length=255, verbose_name='Número de terreno', default=partial(get_valor_default, campo=models.CharField))
    condicion_de_cultivo_campo = models.CharField(max_length=255, verbose_name='Condición de cultivo_campo', default=partial(get_valor_default, campo=models.CharField))
    
    # Superficies (en Hectáreas)
    superficie_plantada_hectareas = models.FloatField(verbose_name='Superficie plantada (hectáreas)', default=partial(get_valor_default, campo=models.FloatField))

    # Drenaje
    sistema_de_drenaje = models.CharField(max_length=255, verbose_name='Sistema de drenaje', default=partial(get_valor_default, campo=models.CharField))
    porcentaje_cubre_sistema_drenaje = models.IntegerField(verbose_name='Porcentaje que cubre el sistema de drenaje', default=partial(get_valor_default, campo=models.IntegerField))

    # Riego
    uso_de_riego = models.CharField(max_length=255, verbose_name='Uso de riego', default=partial(get_valor_default, campo=models.CharField))
    superficie_regada_hectareas = models.FloatField(verbose_name='Superficie regada (hectáreas)', default=partial(get_valor_default, campo=models.FloatField))
    riego_surcos_porcentaje = models.IntegerField(verbose_name='Riego por surcos (%)', default=partial(get_valor_default, campo=models.IntegerField))
    riego_aspersion_porcentaje = models.IntegerField(verbose_name='Riego por aspersión (%)', default=partial(get_valor_default, campo=models.IntegerField))
    riego_microaspersion_porcentaje = models.IntegerField(verbose_name='Riego por microaspersión (%)', default=partial(get_valor_default, campo=models.IntegerField))
    riego_goteo_porcentaje = models.IntegerField(verbose_name='Riego por goteo (%)', default=partial(get_valor_default, campo=models.IntegerField))
    riego_nebulizacion_porcentaje = models.IntegerField(verbose_name='Riego por nebulización (%)', default=partial(get_valor_default, campo=models.IntegerField))
    riego_otro_porcentaje = models.IntegerField(verbose_name='Riego por otro medio (%)', default=partial(get_valor_default, campo=models.IntegerField))

    # Uso de Fertilizantes
    uso_de_fertilizantes = models.CharField(max_length=255, verbose_name='Uso de fertilizantes', default=partial(get_valor_default, campo=models.CharField))
    uso_de_fertilizantes_organicos = models.CharField(max_length=255, verbose_name='Uso de fertilizantes orgánicos', default=partial(get_valor_default, campo=models.CharField))
    
    # Orgánicos
    cantidad_de_fertilizante_organico_estiercoles = models.FloatField(verbose_name='Cantidad de fertilizante orgánico - estiércoles', default=partial(get_valor_default, campo=models.FloatField))
    unidad_de_medida_estiercoles = models.CharField(max_length=255, verbose_name='Unidad de medida estiércoles', default=partial(get_valor_default, campo=models.CharField))
    
    cantidad_de_fertilizante_organico_fermentados = models.FloatField(verbose_name='Cantidad de fertilizante orgánico - fermentados', default=partial(get_valor_default, campo=models.FloatField))
    unidad_de_medida_fermentados = models.CharField(max_length=255, verbose_name='Unidad de medida fermentados', default=partial(get_valor_default, campo=models.CharField))
    
    cantidad_de_fertilizante_organico_liquidos = models.FloatField(verbose_name='Cantidad de fertilizante orgánico - líquidos', default=partial(get_valor_default, campo=models.FloatField))
    unidad_de_medida_liquidos = models.CharField(max_length=255, verbose_name='Unidad de medida líquidos', default=partial(get_valor_default, campo=models.CharField))
    
    # Químicos
    uso_de_fertilizantes_quimicos = models.CharField(max_length=255, verbose_name='Uso de fertilizantes químicos', default=partial(get_valor_default, campo=models.CharField))
    
    cantidad_de_fertilizante_quimicos_npk = models.FloatField(verbose_name='Cantidad de fertilizante químico - NPK', default=partial(get_valor_default, campo=models.FloatField))
    unidad_de_medida_quimicos_npk = models.CharField(max_length=255, verbose_name='Unidad de medida NPK', default=partial(get_valor_default, campo=models.CharField))
    
    cantidad_de_fertilizante_quimicos_nitrogenado = models.FloatField(verbose_name='Cantidad de fertilizante químico - Nitrogenado', default=partial(get_valor_default, campo=models.FloatField))
    unidad_de_medida_quimicos_nitrogenado = models.CharField(max_length=255, verbose_name='Unidad de medida Nitrogenado', default=partial(get_valor_default, campo=models.CharField))
    
    cantidad_de_fertilizante_quimicos_fosfatado = models.FloatField(verbose_name='Cantidad de fertilizante químico - Fosfatado', default=partial(get_valor_default, campo=models.FloatField))
    unidad_de_medida_quimicos_fosfatado = models.CharField(max_length=255, verbose_name='Unidad de medida Fosfatado', default=partial(get_valor_default, campo=models.CharField))
    
    cantidad_de_fertilizante_quimicos_potasico = models.FloatField(verbose_name='Cantidad de fertilizante químico - Potásico', default=partial(get_valor_default, campo=models.FloatField))
    unidad_de_medida_quimicos_potasico = models.CharField(max_length=255, verbose_name='Unidad de medida Potásico', default=partial(get_valor_default, campo=models.CharField))

    # Plaguicidas
    uso_de_plaguicidas = models.CharField(max_length=255, verbose_name='Uso de plaguicidas', default=partial(get_valor_default, campo=models.CharField))
    uso_de_plaguicidas_organicos = models.CharField(max_length=255, verbose_name='Uso de plaguicidas orgánicos', default=partial(get_valor_default, campo=models.CharField))
    
    cantidad_de_plaguicida_organico = models.FloatField(verbose_name='Cantidad de plaguicida orgánico', default=partial(get_valor_default, campo=models.FloatField))
    unidad_de_medida_plaguicida_organico = models.CharField(max_length=255, verbose_name='Unidad de medida plaguicida orgánico', default=partial(get_valor_default, campo=models.CharField))
    
    uso_de_plaguicidas_quimicos = models.CharField(max_length=255, verbose_name='Uso de plaguicidas químicos', default=partial(get_valor_default, campo=models.CharField))
    
    cantidad_de_plaguicida_quimico_herbicida = models.FloatField(verbose_name='Cantidad de plaguicida químico - herbicida', default=partial(get_valor_default, campo=models.FloatField))
    unidad_de_medida_quimico_herbicida = models.CharField(max_length=255, verbose_name='Unidad de medida herbicida', default=partial(get_valor_default, campo=models.CharField))
    color_de_etiqueta_herbicida = models.CharField(max_length=255, verbose_name='Color etiqueta herbicida', default=partial(get_valor_default, campo=models.CharField))

    cantidad_de_plaguicida_quimico_insecticida = models.FloatField(verbose_name='Cantidad de plaguicida químico - insecticida', default=partial(get_valor_default, campo=models.FloatField))
    unidad_de_medida_quimico_insecticida = models.CharField(max_length=255, verbose_name='Unidad de medida insecticida', default=partial(get_valor_default, campo=models.CharField))
    color_de_etiqueta_insecticida = models.CharField(max_length=255, verbose_name='Color etiqueta insecticida', default=partial(get_valor_default, campo=models.CharField))

    cantidad_de_plaguicida_quimico_fungicida = models.FloatField(verbose_name='Cantidad de plaguicida químico - fungicida', default=partial(get_valor_default, campo=models.FloatField))
    unidad_de_medida_quimico_fungicida = models.CharField(max_length=255, verbose_name='Unidad de medida fungicida', default=partial(get_valor_default, campo=models.CharField))
    color_de_etiqueta_fungicida = models.CharField(max_length=255, verbose_name='Color etiqueta fungicida', default=partial(get_valor_default, campo=models.CharField))

    cantidad_de_plaguicida_quimico_otros = models.FloatField(verbose_name='Cantidad de plaguicida químico - otros', default=partial(get_valor_default, campo=models.FloatField))
    unidad_de_medida_quimico_otros = models.CharField(max_length=255, verbose_name='Unidad de medida otros', default=partial(get_valor_default, campo=models.CharField))
    color_de_etiqueta_otros = models.CharField(max_length=255, verbose_name='Color etiqueta otros', default=partial(get_valor_default, campo=models.CharField))

    # Trabajadores
    trabajadores_ocasionales_contratados = models.IntegerField(verbose_name='Trabajadores Ocasionales contratados', default=partial(get_valor_default, campo=models.IntegerField))
    trabajadores_familiares = models.IntegerField(verbose_name='Trabajadores Familiares', default=partial(get_valor_default, campo=models.IntegerField))

    # Clasificación por Región y Cultivos
    clave_de_cultivo_publicacion = models.CharField(max_length=255, verbose_name='Clave de cultivo (publicación)', default=partial(get_valor_default, campo=models.CharField))
    sierra = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    costa = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    amazonia = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    zona_no_delimitada = models.CharField(max_length=255, verbose_name='Zona no Delimitada', default=partial(get_valor_default, campo=models.CharField))

    codigo_pasto_brachiaria = models.CharField(max_length=255, verbose_name='Código de pasto - Brachiaria', default=partial(get_valor_default, campo=models.CharField))
    codigo_pasto_gramalote = models.CharField(max_length=255, verbose_name='Código de pasto - Gramalote', default=partial(get_valor_default, campo=models.CharField))
    codigo_pasto_miel = models.CharField(max_length=255, verbose_name='Código de pasto - Pasto miel', default=partial(get_valor_default, campo=models.CharField))
    codigo_pasto_saboya = models.CharField(max_length=255, verbose_name='Código de pasto - Saboya', default=partial(get_valor_default, campo=models.CharField))
    codigo_pasto_otros = models.CharField(max_length=255, verbose_name='Código de pasto - Otros pastos', default=partial(get_valor_default, campo=models.CharField))
    codigo_pasto_mixto = models.CharField(max_length=255, verbose_name='Código de pasto - Pasto mixto', default=partial(get_valor_default, campo=models.CharField))

    # Totales y Estadísticas Generales
    total_nacional_cadena = models.CharField(max_length=255, verbose_name='Total Nacional (Cadena)', default=partial(get_valor_default, campo=models.CharField))
    total_nacional_numerico = models.FloatField(verbose_name='Total Nacional', default=partial(get_valor_default, campo=models.FloatField))
    factor_de_expansion = models.FloatField(verbose_name='Factor de expansión', default=partial(get_valor_default, campo=models.FloatField))
    
    tipo_fertilizante_organico_estiercoles = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    descripcion_fertilizante_organico_estiercoles = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    tipo_fertilizante_organico_fermentados = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    descripcion_fertilizante_organico_fermentados = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    tipo_fertilizante_organico_liquidos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    descripcion_fertilizante_organico_liquidos = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    cantidad_plaguicida_organico_litros = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    cantidad_plaguicida_organico_kilos = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    cantidad_fertilizante_estiercoles_producido_finca = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    cantidad_fertilizante_estiercoles_comprado = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    cantidad_fertilizante_fermentado_producido_finca = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    cantidad_fertilizante_fermentado_comprado = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    cantidad_fertilizante_liquido_producido_finca = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    cantidad_fertilizante_liquido_comprado = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    cantidad_plaguicida_organico_producido_finca = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    cantidad_plaguicida_organico_comprado = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    tipo_de_abono_organico_solido = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    tipo_de_abono_organico_liquido = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    tipo_de_abono_quimico_npk = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    tipo_de_abono_quimico_nitrogenado = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    tipo_de_abono_quimico_fosfatado = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    tipo_de_abono_quimico_potasico = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    trabajadores_contratados_hombres = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    trabajadores_contratados_mujeres = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    orden_de_asociamiento = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    edad_de_la_plantacion_campo = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    distancia_entre_plantas_1 = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    distancia_entre_plantas_2 = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    semillas_de_mas_uso_campo = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    superficie_en_edad_productiva_hectareas = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    superficie_cosechada_hectareas = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    razon_de_perdida_de_superficie_campo = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    cantidad_cosechada = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    nombre_de_la_unidad_de_cosecha = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    equivalencia_en_libras_de_la_unidad_cosechada = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    estado_primario_de_la_cosecha = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    cantidad_vendida = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    nombre_de_la_unidad_de_venta = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    equivalencia_en_libras_de_la_unidad_vendida = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    estado_primario_de_la_venta = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    autoconsumo = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    almacenamiento = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    desperdicio = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    alimento_para_animales = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    semilla = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    otro_destino = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    total_nacional = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    produccion_toneladas_metricas = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    ventas_toneladas_metricas = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    superficie_total_perdida = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    perdida_de_superficie_sequia = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    perdida_de_superficie_helada = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    perdida_de_superficie_plagas = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    perdida_de_superficie_enfermedades = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    perdida_de_superficie_inundacion = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    perdida_de_superficie_otra = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    edad_de_la_superficie = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    superficie_con_edad_menor_a_10_anos = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    superficie_con_edad_de_10_a_20_anos = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    superficie_con_edad_mayor_a_20_anos = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    superficie_semilla_comun = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    superficie_semilla_mejorada = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    superficie_semilla_hibrida_nacional = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    superficie_semilla_hibrida_internacional = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    superficie_con_riego = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    superficie_con_fertilizantes = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    superficie_con_fitosanitarios = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    condicion_de_cultivo_publicacion = models.CharField(max_length=255, verbose_name='Condicion de cultivo (publicacion)', default=partial(get_valor_default, campo=models.CharField))
    nueva_clave_de_cultivo = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    factor_de_conversion_fresco = models.DecimalField(max_digits=4, decimal_places=2, default=partial(get_valor_default, campo=models.DecimalField))
    factor_de_conversion_seco = models.DecimalField(max_digits=4, decimal_places=2, default=partial(get_valor_default, campo=models.DecimalField))
    control_de_maleza = models.BooleanField(default=partial(get_valor_default, campo=models.BooleanField))
    poda = models.BooleanField(default=partial(get_valor_default, campo=models.BooleanField))
    polinizacion = models.BooleanField(default=partial(get_valor_default, campo=models.BooleanField))
    proteccion_del_fruto = models.BooleanField(default=partial(get_valor_default, campo=models.BooleanField))
    seguro_agricola = models.BooleanField(default=partial(get_valor_default, campo=models.BooleanField))
    kit_agricola_mag = models.BooleanField(default=partial(get_valor_default, campo=models.BooleanField))
    cantidad_comprada_de_semilla = models.DecimalField(max_digits=12, decimal_places=2, default=partial(get_valor_default, campo=models.DecimalField))
    unidad_de_medida_semilla_comprada = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    superficie_plantada_declarada = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    superficie_en_edad_productiva_declarada = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    superficie_cosechada_declarada = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    semillas_de_mas_uso_recodificadas = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    superficie_perdida_publicacion = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    codigo_pasto_raygrass = models.CharField(max_length=255, default=partial(get_valor_default, campo=models.CharField))
    precio_compra_fertilizante_quimico_npk = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    precio_compra_fertilizante_quimico_fosfatado = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    uso_de_riego_declarado = models.BooleanField(default=partial(get_valor_default, campo=models.BooleanField))
    superficie_regada_declarada = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    def get_lista_alias():
        config = Diccionarios.objects.get(modelo="PastoCultivado")
        return config.campos
    
    def get_atributos_incoherentes():
        return ["total_nacional_cadena"]

class UsoSuelo(models.Model):
    identificador = models.ForeignKey(Identificador, null=False, on_delete=models.DO_NOTHING, default=partial(get_valor_default, campo=models.ForeignKey))
    anyo = models.IntegerField(verbose_name='Año', default=partial(get_valor_default, campo=models.IntegerField))
    # Detalle de Terreno y Cultivo
    numero_de_linea = models.CharField(max_length=255, verbose_name='Línea', default=partial(get_valor_default, campo=models.CharField))
    clave_de_cultivo_campo = models.CharField(max_length=255, verbose_name='Clave de cultivo_campo', default=partial(get_valor_default, campo=models.CharField))
    numero_de_terreno = models.CharField(max_length=255, verbose_name='Número de terreno', default=partial(get_valor_default, campo=models.CharField))
    
    # Superficie Específica (hectáreas)
    superficie_hectareas = models.FloatField(verbose_name='Superficie en hectáreas', default=partial(get_valor_default, campo=models.FloatField))
    
    # Categoría y Tenencia
    categoria = models.CharField(max_length=255, verbose_name='Categoría', default=partial(get_valor_default, campo=models.CharField))
    forma_de_tenencia = models.CharField(max_length=255, verbose_name='Forma de tenencia', default=partial(get_valor_default, campo=models.CharField))
    
    # Región
    sierra = models.CharField(max_length=255, verbose_name='Sierra', default=partial(get_valor_default, campo=models.CharField))
    costa = models.CharField(max_length=255, verbose_name='Costa', default=partial(get_valor_default, campo=models.CharField))
    amazonia = models.CharField(max_length=255, verbose_name='Amazonía', default=partial(get_valor_default, campo=models.CharField))
    zona_no_delimitada = models.CharField(max_length=255, verbose_name='Zona no Delimitada', default=partial(get_valor_default, campo=models.CharField))
    
    # Detalle de Usos del Suelo (Identificados en el metadato como Cadena)
    uso_cultivos_permanentes_hectareas = models.CharField(max_length=255, verbose_name='Cultivos Permanentes (Ha)', default=partial(get_valor_default, campo=models.CharField))
    uso_cultivos_transitorios_hectareas = models.CharField(max_length=255, verbose_name='Cultivos Transitorios (Ha)', default=partial(get_valor_default, campo=models.CharField))
    uso_barbecho_hectareas = models.CharField(max_length=255, verbose_name='Barbecho (Ha)', default=partial(get_valor_default, campo=models.CharField))
    uso_descanso_hectareas = models.CharField(max_length=255, verbose_name='Descanso (Ha)', default=partial(get_valor_default, campo=models.CharField))
    uso_pastos_cultivados_hectareas = models.CharField(max_length=255, verbose_name='Pastos Cultivados (Ha)', default=partial(get_valor_default, campo=models.CharField))
    uso_pastos_naturales_hectareas = models.CharField(max_length=255, verbose_name='Pastos Naturales (Ha)', default=partial(get_valor_default, campo=models.CharField))
    uso_paramos_hectareas = models.CharField(max_length=255, verbose_name='Páramos (Ha)', default=partial(get_valor_default, campo=models.CharField))
    uso_montes_y_bosques_naturales_hectareas = models.CharField(max_length=255, verbose_name='Montes y Bosques Naturales (Ha)', default=partial(get_valor_default, campo=models.CharField))
    uso_bosques_artificiales_hectareas = models.CharField(max_length=255, verbose_name='Bosques Artificiales (Ha)', default=partial(get_valor_default, campo=models.CharField))
    uso_otros_usos_hectareas = models.CharField(max_length=255, verbose_name='Otros Usos (Ha)', default=partial(get_valor_default, campo=models.CharField))
    
    # Agrupaciones de Usos
    uso_cultivos_transitorios_y_barbechos_hectareas = models.CharField(max_length=255, verbose_name='Cultivos Transitorios y Barbechos (Ha)', default=partial(get_valor_default, campo=models.CharField))
    uso_montes_y_bosques_hectareas = models.CharField(max_length=255, verbose_name='Montes y Bosques (Ha)', default=partial(get_valor_default, campo=models.CharField))
    
    # Totales Generales
    superficie_total = models.FloatField(verbose_name='Superficie Total', default=partial(get_valor_default, campo=models.FloatField))
    total_nacional_cadena = models.CharField(max_length=255, verbose_name='Total Nacional', default=partial(get_valor_default, campo=models.CharField))
    factor_de_expansion = models.FloatField(verbose_name='Factor de expansión', default=partial(get_valor_default, campo=models.FloatField))
    
    uso_cultivos_permanentes_declarado = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    uso_cultivos_transitorios_declarado = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    uso_barbecho_declarado = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    uso_descanso_declarado = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    uso_pastos_cultivados_declarado = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    uso_pastos_naturales_declarado = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    uso_paramos_declarado = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    uso_montes_y_bosques_naturales_declarado = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    uso_bosques_artificiales_declarado = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    uso_otros_usos_declarado = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    superficie_total_declarada = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    superficie_total_us_hectareas = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    uso_cultivos_transitorios_y_barbechos_declarado = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    uso_montes_y_bosques_declarado = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    limites_terreno = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    uso_cultivos_permanentes_hectareas_calculadas = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    uso_descanso_hectareas_calculadas = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    uso_pastos_cultivados_hectareas_calculadas = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    uso_pastos_naturales_hectareas_calculadas = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    uso_paramos_hectareas_calculadas = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    uso_otros_usos_hectareas_calculadas = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    uso_cultivos_transitorios_y_barbechos_hectareas_calculadas = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    uso_montes_y_bosques_hectareas_calculadas = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    uso_montes_y_bosques_naturales_hectareas_calculadas = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))

    def get_lista_alias():
        config = Diccionarios.objects.get(modelo="UsoSuelo")
        return config.campos
    
    def get_atributos_incoherentes():
        return ["total_nacional_cadena"]

class VentaGanadoOvino(models.Model):
    identificador = models.ForeignKey(Identificador, null=False, on_delete=models.DO_NOTHING, default=partial(get_valor_default, campo=models.ForeignKey))
    anyo = models.IntegerField(verbose_name='Año', default=partial(get_valor_default, campo=models.IntegerField))
    # Ventas Detalladas
    machos_menores_6_meses = models.IntegerField(verbose_name='Número de cabezas de machos menores de 6 meses', default=partial(get_valor_default, campo=models.IntegerField))
    machos_mayores_6_meses = models.IntegerField(verbose_name='Número de cabezas de machos mayores de 6 meses', default=partial(get_valor_default, campo=models.IntegerField))
    hembras_menores_6_meses = models.IntegerField(verbose_name='Número de cabezas de hembras menores de 6 meses', default=partial(get_valor_default, campo=models.IntegerField))
    hembras_mayores_6_meses = models.IntegerField(verbose_name='Número de cabezas de hembras mayores de 6 meses', default=partial(get_valor_default, campo=models.IntegerField))

    # Clasificación por Región
    sierra = models.CharField(max_length=255, verbose_name='Sierra', default=partial(get_valor_default, campo=models.CharField))
    costa = models.CharField(max_length=255, verbose_name='Costa', default=partial(get_valor_default, campo=models.CharField))
    amazonia = models.CharField(max_length=255, verbose_name='Amazonía', default=partial(get_valor_default, campo=models.CharField))
    zona_no_delimitada = models.CharField(max_length=255, verbose_name='Zona no Delimitada', default=partial(get_valor_default, campo=models.CharField))

    # Totales y Estadísticas Agregadas
    total_nacional = models.CharField(max_length=255, verbose_name='Total Nacional', default=partial(get_valor_default, campo=models.CharField))
    total_venta_menores = models.IntegerField(verbose_name='Venta de menores', default=partial(get_valor_default, campo=models.IntegerField))
    total_venta_mayores = models.IntegerField(verbose_name='Venta de mayores', default=partial(get_valor_default, campo=models.IntegerField))
    total_venta = models.FloatField(verbose_name='Total de venta general', default=partial(get_valor_default, campo=models.FloatField))
    
    # Variable Estadística
    factor_de_expansion = models.FloatField(verbose_name='Factor de expansión', default=partial(get_valor_default, campo=models.FloatField))
    
    ventas_machos_menores_6_meses_camal = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    ventas_machos_menores_6_meses_feria = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    ventas_machos_menores_6_meses_intermediario = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    peso_venta_machos_menores_6_meses = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    unidad_medida_machos_menores_6_meses = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    ventas_machos_mayores_6_meses_camal = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    ventas_machos_mayores_6_meses_feria = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    ventas_machos_mayores_6_meses_intermediario = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    peso_venta_machos_mayores_6_meses = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    unidad_medida_machos_mayores_6_meses = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    ventas_hembras_menores_6_meses_camal = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    ventas_hembras_menores_6_meses_feria = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    ventas_hembras_menores_6_meses_intermediario = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    peso_venta_hembras_menores_6_meses = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    unidad_medida_hembras_menores_6_meses = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    ventas_hembras_mayores_6_meses_camal = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    ventas_hembras_mayores_6_meses_feria = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    ventas_hembras_mayores_6_meses_intermediario = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    peso_venta_hembras_mayores_6_meses = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    unidad_medida_hembras_mayores_6_meses = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    total_sacrificados = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    total_machos_y_hembras_vendidos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    def get_lista_alias():
        config = Diccionarios.objects.get(modelo="VentaGanadoOvino")
        return config.campos
    
    def get_atributos_incoherentes():
        return ["total_nacional"]
    
class VentaGanadoPorcino(models.Model):
    identificador = models.ForeignKey(Identificador, null=False, on_delete=models.DO_NOTHING, default=partial(get_valor_default, campo=models.ForeignKey))
    anyo = models.IntegerField(verbose_name='Año', default=partial(get_valor_default, campo=models.IntegerField))
    # Ventas Detalladas
    ventas_machos_menores_2_meses = models.IntegerField(verbose_name='Ventas machos menores de 2 meses', default=partial(get_valor_default, campo=models.IntegerField))
    ventas_machos_mayores_2_meses = models.IntegerField(verbose_name='Ventas machos mayores de 2 meses', default=partial(get_valor_default, campo=models.IntegerField))
    ventas_hembras_menores_2_meses = models.IntegerField(verbose_name='Ventas hembras menores de 2 meses', default=partial(get_valor_default, campo=models.IntegerField))
    ventas_hembras_mayores_2_meses = models.IntegerField(verbose_name='Ventas hembras mayores de 2 meses', default=partial(get_valor_default, campo=models.IntegerField))

    # Sacrificio
    total_sacrificados = models.IntegerField(verbose_name='Total sacrificados', default=partial(get_valor_default, campo=models.IntegerField))

    # Totales de Venta Agrupados
    total_venta_menores = models.IntegerField(verbose_name='Venta total de menores', default=partial(get_valor_default, campo=models.IntegerField))
    total_venta_mayores = models.IntegerField(verbose_name='Venta total de mayores', default=partial(get_valor_default, campo=models.IntegerField))
    total_venta_general = models.IntegerField(verbose_name='Total venta general', default=partial(get_valor_default, campo=models.IntegerField))

    # Clasificación por Región
    sierra = models.CharField(max_length=255, verbose_name='Sierra', default=partial(get_valor_default, campo=models.CharField))
    costa = models.CharField(max_length=255, verbose_name='Costa', default=partial(get_valor_default, campo=models.CharField))
    amazonia = models.CharField(max_length=255, verbose_name='Amazonía', default=partial(get_valor_default, campo=models.CharField))
    zona_no_delimitada = models.CharField(max_length=255, verbose_name='Zona no Delimitada', default=partial(get_valor_default, campo=models.CharField))

    # Totales y Variable Estadística
    total_nacional = models.CharField(max_length=255, verbose_name='Total Nacional', default=partial(get_valor_default, campo=models.CharField))
    factor_de_expansion = models.FloatField(verbose_name='Factor de expansión', default=partial(get_valor_default, campo=models.FloatField))

    ventas_machos_menores_2_meses_camal = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    ventas_machos_menores_2_meses_feria = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    ventas_machos_menores_2_meses_intermediario = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    peso_venta_machos_menores_2_meses = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    unidad_medida_machos_menores_2_meses = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    ventas_machos_mayores_2_meses_camal = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    ventas_machos_mayores_2_meses_feria = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    ventas_machos_mayores_2_meses_intermediario = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    peso_venta_machos_mayores_2_meses = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    unidad_medida_machos_mayores_2_meses = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    ventas_hembras_menores_2_meses_camal = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    ventas_hembras_menores_2_meses_feria = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    ventas_hembras_menores_2_meses_intermediario = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    peso_venta_hembras_menores_2_meses = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    unidad_medida_hembras_menores_2_meses = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    ventas_hembras_mayores_2_meses_camal = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    ventas_hembras_mayores_2_meses_feria = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    ventas_hembras_mayores_2_meses_intermediario = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    peso_venta_hembras_mayores_2_meses = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    unidad_medida_hembras_mayores_2_meses = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))
    factor_expansion_ventas = models.FloatField(default=partial(get_valor_default, campo=models.FloatField))
    total_machos_y_hembras_vendidos = models.IntegerField(default=partial(get_valor_default, campo=models.IntegerField))

    def get_lista_alias():
        config = Diccionarios.objects.get(modelo="VentaGanadoPorcino")
        return config.campos
    
    def get_atributos_incoherentes():
        return ["total_nacional"]

class VentaGanadoVacuno(models.Model):
    # Identificadores y Temporalidad
    identificador = models.ForeignKey('Identificador', null=False, on_delete=models.DO_NOTHING, default=partial(get_valor_default, campo=models.ForeignKey))
    anyo = models.IntegerField(verbose_name='Año', default=partial(get_valor_default, campo=models.IntegerField))

    # =========================================================================
    # 1. MACHOS - MENORES A 1 AÑO (TERNEROS)
    # =========================================================================
    ventas_terneros_camal = models.IntegerField(verbose_name='Número de cabezas terneros en Camal', default=partial(get_valor_default, campo=models.IntegerField))
    ventas_terneros_feria = models.IntegerField(verbose_name='Número de cabezas terneros en Feria', default=partial(get_valor_default, campo=models.IntegerField))
    ventas_terneros_intermediario = models.IntegerField(verbose_name='Número de cabezas terneros en Intermediario', default=partial(get_valor_default, campo=models.IntegerField))
    ventas_terneros = models.IntegerField(verbose_name='Total de machos vendidos menores a 1 año (Terneros)', default=partial(get_valor_default, campo=models.IntegerField))
    precio_venta_terneros = models.FloatField(verbose_name='Precio de venta terneros', default=partial(get_valor_default, campo=models.FloatField))
    peso_venta_terneros = models.FloatField(verbose_name='Peso promedio de venta terneros', default=partial(get_valor_default, campo=models.FloatField))
    unidad_medida_terneros = models.IntegerField(verbose_name='Unidad de medida terneros (1: Libra / 2: Kilogramo)', default=partial(get_valor_default, campo=models.IntegerField))

    # =========================================================================
    # 2. MACHOS - DE 1 A MENOS DE 2 AÑOS (TORETES)
    # =========================================================================
    ventas_toretes_camal = models.IntegerField(verbose_name='Número de cabezas toretes en Camal', default=partial(get_valor_default, campo=models.IntegerField))
    ventas_toretes_feria = models.IntegerField(verbose_name='Número de cabezas toretes en Feria', default=partial(get_valor_default, campo=models.IntegerField))
    ventas_toretes_intermediario = models.IntegerField(verbose_name='Número de cabezas toretes en Intermediario', default=partial(get_valor_default, campo=models.IntegerField))
    ventas_toretes = models.IntegerField(verbose_name='Total de machos vendidos de 1 a menos de 2 años (Toretes)', default=partial(get_valor_default, campo=models.IntegerField))
    precio_venta_toretes = models.FloatField(verbose_name='Precio de venta toretes', default=partial(get_valor_default, campo=models.FloatField))
    peso_venta_toretes = models.FloatField(verbose_name='Peso promedio de venta toretes', default=partial(get_valor_default, campo=models.FloatField))
    unidad_medida_toretes = models.IntegerField(verbose_name='Unidad de medida toretes (1: Libra / 2: Kilogramo)', default=partial(get_valor_default, campo=models.IntegerField))

    # =========================================================================
    # 3. MACHOS - DE 2 O MÁS AÑOS (TOROS)
    # =========================================================================
    ventas_toros_camal = models.IntegerField(verbose_name='Número de cabezas toros en Camal', default=partial(get_valor_default, campo=models.IntegerField))
    ventas_toros_feria = models.IntegerField(verbose_name='Número de cabezas toros en Feria', default=partial(get_valor_default, campo=models.IntegerField))
    ventas_toros_intermediario = models.IntegerField(verbose_name='Número de cabezas toros en Intermediario', default=partial(get_valor_default, campo=models.IntegerField))
    ventas_toros = models.IntegerField(verbose_name='Total de machos vendidos de 2 o más años (Toros)', default=partial(get_valor_default, campo=models.IntegerField))
    precio_venta_toros = models.FloatField(verbose_name='Precio de venta toros', default=partial(get_valor_default, campo=models.FloatField))
    peso_venta_toros = models.FloatField(verbose_name='Peso promedio de venta toros', default=partial(get_valor_default, campo=models.FloatField))
    unidad_medida_toros = models.IntegerField(verbose_name='Unidad de medida toros (1: Libra / 2: Kilogramo)', default=partial(get_valor_default, campo=models.IntegerField))

    # =========================================================================
    # 4. HEMBRAS - MENORES A 1 AÑO (TERNERAS)
    # =========================================================================
    ventas_terneras_camal = models.IntegerField(verbose_name='Número de cabezas terneras en Camal', default=partial(get_valor_default, campo=models.IntegerField))
    ventas_terneras_feria = models.IntegerField(verbose_name='Número de cabezas terneras en Feria', default=partial(get_valor_default, campo=models.IntegerField))
    ventas_terneras_intermediario = models.IntegerField(verbose_name='Número de cabezas terneras en Intermediario', default=partial(get_valor_default, campo=models.IntegerField))
    ventas_terneras = models.IntegerField(verbose_name='Total de hembras vendidas menores a 1 año (Terneras)', default=partial(get_valor_default, campo=models.IntegerField))
    precio_venta_terneras = models.FloatField(verbose_name='Precio de venta terneras', default=partial(get_valor_default, campo=models.FloatField))
    peso_venta_terneras = models.FloatField(verbose_name='Peso promedio de venta terneras', default=partial(get_valor_default, campo=models.FloatField))
    unidad_medida_terneras = models.IntegerField(verbose_name='Unidad de medida terneras (1: Libra / 2: Kilogramo)', default=partial(get_valor_default, campo=models.IntegerField))

    # =========================================================================
    # 5. HEMBRAS - DE 1 A MENOS DE 2 AÑOS (VACONAS)
    # =========================================================================
    ventas_vaconas_camal = models.IntegerField(verbose_name='Número de cabezas vaconas en Camal', default=partial(get_valor_default, campo=models.IntegerField))
    ventas_vaconas_feria = models.IntegerField(verbose_name='Número de cabezas vaconas en Feria', default=partial(get_valor_default, campo=models.IntegerField))
    ventas_vaconas_intermediario = models.IntegerField(verbose_name='Número de cabezas vaconas en Intermediario', default=partial(get_valor_default, campo=models.IntegerField))
    ventas_vaconas = models.IntegerField(verbose_name='Total de hembras vendidas de 1 a menos de 2 años (Vaconas)', default=partial(get_valor_default, campo=models.IntegerField))
    precio_venta_vaconas = models.FloatField(verbose_name='Precio de venta vaconas', default=partial(get_valor_default, campo=models.FloatField))
    peso_venta_vaconas = models.FloatField(verbose_name='Peso promedio de venta vaconas', default=partial(get_valor_default, campo=models.FloatField))
    unidad_medida_vaconas = models.IntegerField(verbose_name='Unidad de medida vaconas (1: Libra / 2: Kilogramo)', default=partial(get_valor_default, campo=models.IntegerField))

    # =========================================================================
    # 6. HEMBRAS - DE 2 O MÁS AÑOS (VACAS)
    # =========================================================================
    ventas_vacas_camal = models.IntegerField(verbose_name='Número de cabezas vacas en Camal', default=partial(get_valor_default, campo=models.IntegerField))
    ventas_vacas_feria = models.IntegerField(verbose_name='Número de cabezas vacas en Feria', default=partial(get_valor_default, campo=models.IntegerField))
    ventas_vacas_intermediario = models.IntegerField(verbose_name='Número de cabezas vacas en Intermediario', default=partial(get_valor_default, campo=models.IntegerField))
    ventas_vacas = models.IntegerField(verbose_name='Total de hembras vendidas de 2 o más años (Vacas)', default=partial(get_valor_default, campo=models.IntegerField))
    precio_venta_vacas = models.FloatField(verbose_name='Precio de venta vacas', default=partial(get_valor_default, campo=models.FloatField))
    peso_venta_vacas = models.FloatField(verbose_name='Peso promedio de venta vacas', default=partial(get_valor_default, campo=models.FloatField))
    unidad_medida_vacas = models.IntegerField(verbose_name='Unidad de medida vacas (1: Libra / 2: Kilogramo)', default=partial(get_valor_default, campo=models.IntegerField))

    # =========================================================================
    # 7. TOTALES Y SUBTOTALES AGRUPADOS
    # =========================================================================
    subtotal_ventas_machos = models.IntegerField(verbose_name='Subtotal de ventas machos', default=partial(get_valor_default, campo=models.IntegerField))
    subtotal_ventas_hembras = models.IntegerField(verbose_name='Subtotal de ventas hembras', default=partial(get_valor_default, campo=models.IntegerField))
    total_machos_y_hembras_vendidos = models.IntegerField(verbose_name='Total machos y hembras vendidos', default=partial(get_valor_default, campo=models.IntegerField))

    # =========================================================================
    # 8. CLASIFICACIÓN POR REGIÓN
    # =========================================================================
    sierra = models.CharField(max_length=255, verbose_name='Sierra', default=partial(get_valor_default, campo=models.CharField))
    costa = models.CharField(max_length=255, verbose_name='Costa', default=partial(get_valor_default, campo=models.CharField))
    amazonia = models.CharField(max_length=255, verbose_name='Amazonía', default=partial(get_valor_default, campo=models.CharField))
    zona_no_delimitada = models.CharField(max_length=255, verbose_name='Zona no Delimitada', default=partial(get_valor_default, campo=models.CharField))
    total_nacional = models.CharField(max_length=255, verbose_name='Total Nacional', default=partial(get_valor_default, campo=models.CharField))

    # =========================================================================
    # 9. VARIABLE ESTADÍSTICA
    # =========================================================================
    factor_de_expansion = models.FloatField(verbose_name='Factor de expansión', default=partial(get_valor_default, campo=models.FloatField))

    def get_lista_alias():
        config = Diccionarios.objects.get(modelo="VentaGanadoVacuno")
        return config.campos

    def get_atributos_incoherentes():
        return ["total_nacional"]
