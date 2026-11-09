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
        return {
            "factor_arboles_dispersos": ["ad_factf"],
            "venta_mercado_nacional": ["ad_venmernac"],
            "numero_terreno": ["ad_numt","su_numt"],
            "numero_linea": ["ad_numl"],
            "clave_cultivo": ["rc_clacul"],
            "numero_arboles": ["ad_k604"],
            "cantidad_cosechada": ["ad_k605"],
            "nombre_unidad_cosecha": ["ad_k606"],
            "libras_unidad_cosecha": ["ad_k607"],
            "estado_primario_cosecha": ["ad_k609"],
            "cantidad_vendida": ["ad_k610"],
            "nombre_unidad_venta": ["ad_k611"],
            "libras_unidad_venta": ["ad_k612"],
            "estado_primario_venta": ["ad_k614"],
            "autoconsumo": ["ad_autoconsumo"],
            "clave_cultivo_publicacion": ["ad_clavecu"],
            "produccion_tm": ["ad_prod"],

            "claves_cultivo_un_solo_estado_primario" : ["ad_nclav"],
            "superficie_total_terrenos" : ["su_k202ha"],

            "ventas_ton_metricas_ac" : ["ad_venmeriac"],
            "ventas_ton_metricas_int" : ["ad_venmerint"],
            

            "ventas_totales": ["ventas","ad_vent","ad_ventas"],
            "total_nacional": ["ad_tn"],
            "factor_expansion": ["fact_exp_fin"],
        }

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
        return {
            "autoconsumo_declarado_gallos": ["ac_k031211"],
            "autoconsumo_declarado_pollos": ["ac_k031212"],
            "autoconsumo_declarado_patos": ["ac_k031213"],
            "autoconsumo_declarado_pavos": ["ac_k031214"],
            "superficie_cuestionario": ["ac_sup_cuest"],
            "existencia_gallos_gallinas": ["ac_k1201"],
            "existencia_pollos_pollitas": ["ac_k1202"],
            "existencia_patos": ["ac_k1203"],
            "existencia_pavos": ["ac_k1204"],
            "consumo_aves_campo": ["ac_k1210","ac_k0210"],
            "ventas_gallos_gallinas": ["ac_k021211"],
            "ventas_pollos_pollitas": ["ac_k021212"],
            "ventas_patos": ["ac_k021213"],
            "ventas_pavos": ["ac_k021214"],
            "autoconsumo_gallos": ["ac_cons_gallos"],
            "autoconsumo_pollos": ["ac_cons_pollitos"],
            "autoconsumo_patos": ["ac_cons_patos"],
            "autoconsumo_pavos": ["ac_cons_pavos"],
            "produccion_destinos_huevos": ["ac_k1215"],
            "produccion_huevos": ["ac_k1216"],
            "autoconsumo_huevos": ["ac_k1217"],
            "ventas_huevos": ["ac_k1218"],
            "otros_destinos_huevos": ["ac_k1219"],
            "region_sierra": ["ac_trs"],
            "region_costa": ["ac_trc"],
            "region_amazonia": ["ac_tro"],
            "zona_no_delimitada": ["ac_znd","ac_tznd"],
            "total_nacional": ["ac_tn"],
            "total_general": ["ac_total"],
            "ventas_totales_gallos": ["ac_vengayga"],
            "autoconsumo_totales_gallos": ["ac_autogayga"],
            "ventas_totales_pollos": ["ac_venpoypo"],
            "autoconsumo_totales_pollos": ["ac_autopoypo"],
            "ventas_totales_patos": ["ac_venpatos"],
            "autoconsumo_totales_patos": ["ac_autopatos"],
            "ventas_totales_pavos": ["ac_venpavos"],
            "autoconsumo_totales_pavos": ["ac_autopavos"],
            "total_existencia_aves": ["aves_existencia"],
            "total_ventas_aves": ["aves_ventas"],
            "total_autoconsumo_aves": ["aves_autoconsumo"],
            "factor_expansion": ["fact_exp_fin"]
        }
   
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
        return {
            "superficie_cuestionario": ["ap_sup_cuest"],
            "factor_expansion_pollos_huevos": ["factor_pollos_huevos", "fact_exp_fin_pollosaño_huevos"],
            "factor_expansion_pollos_engorde": ["fact_exp_fin_pollos_engorde", "fact_exp_fin_engorde"],
            "actividad_plantel": ["ap_k1221"],

            "capacidad_gallinas_ponedoras": ["ap_capacponedoras"],
            "capacidad_gallinas_reproductoras": ["ap_capacreproductoras"],
            "capacidad_pollos": ["ap_capacpollitos"],
            "capacidad_avestruces": ["ap_capacavestruces"],
            "capacidad_pavos": ["ap_capacpavos"],
            "capacidad_codornices": ["ap_capaccodornices"],

            "existencia_gallinas_ponedoras": ["ap_k1222"],
            "existencia_gallinas_reproductoras": ["ap_k1223"],
            "existencia_pollos": ["ap_k1224"],
            "existencia_avestruces": ["ap_k1225"],
            "existencia_pavos": ["ap_k1226"],
            "existencia_codornices": ["ap_k1227"],

            "total_anual_gallinas_ponedoras": ["ap_ctponedoras"],
            "total_anual_gallinas_reproductoras": ["ap_ctreproductoras"],
            "total_anual_pollos": ["ap_ctpollitos"],
            "total_anual_avestruces": ["ap_ctavestruces"],
            "total_anual_pavos": ["ap_ctpavos"],
            "total_anual_codornices": ["ap_ctcodornices"],

            "vendio_o_consumio_aves": ["ap_k1230"],

            "autoconsumo_gallinas_ponedoras": ["ap_cons_gapo","ap_k061231"],
            "autoconsumo_gallinas_reproductoras": ["ap_cons_gare","ap_k061232"],
            "autoconsumo_pollos": ["ap_cons_polli","ap_k061233"],
            "autoconsumo_avestruces": ["ap_cons_avest","ap_k061234"],
            "autoconsumo_pavos": ["ap_cons_pavos","ap_k061235"],
            "autoconsumo_codornices": ["ap_cons_codor","ap_k061236"],

            "ventas_carne_gallinas_ponedoras": ["ap_vcar_gapo"],
            "ventas_carne_gallinas_reproductoras": ["ap_vcar_gare"],
            "ventas_carne_pollos": ["ap_vcar_polli"],
            "ventas_carne_avestruces": ["ap_vcar_avest"],
            "ventas_carne_pavos": ["ap_vcar_pavos"],
            "ventas_carne_codornices": ["ap_vcar_codor"],

            "ventas_pie_gallinas_ponedoras": ["ap_vpie_gapo"],
            "ventas_pie_gallinas_reproductoras": ["ap_vpie_gare"],
            "ventas_pie_pollos": ["ap_vpie_polli"],
            "ventas_pie_avestruces": ["ap_vpie_avest"],
            "ventas_pie_pavos": ["ap_vpie_pavos"],
            "ventas_pie_codornices": ["ap_vpie_codor"],

            "hubo_produccion_huevos_aves": ["ap_k1237"],
            "produccion_huevos": ["ap_k1238"],
            "autoconsumo_huevos": ["ap_k1239"],
            "ventas_huevos": ["ap_k1240"],
            "otros_destinos_huevos": ["ap_k1241"],
            "meses_recoge_huevos": ["ap_mesesrecoge"],

            "hubo_produccion_huevos_codorniz": ["ap_existe_hcodor"],
            "produccion_huevos_codorniz": ["ap_prod_hcodor"],
            "autoconsumo_huevos_codorniz": ["ap_cons_hcodor"],
            "ventas_huevos_codorniz": ["ap_venta_hcodor"],
            "otros_destinos_huevos_codorniz": ["ap_otros_hcodor"],

            "aplico_vacunacion": ["ap_vacuna_aves"],
            "principal_enfermedad": ["ap_enfermedad_aves"],

            "region_sierra": ["ap_trs"],
            "region_costa": ["ap_trc"],
            "region_amazonia": ["ap_tro"],
            "zona_no_delimitada": ["ap_znd", "ap_tznd"],

            "total_nacional": ["ap_tn"],
            "total_aves": ["ap_total"],

            "numero_aves_vendidas_gallinas_ponedoras": ["ap_k051231"],
            "numero_aves_vendidas_gallinas_reproductoras": ["ap_k051232"],
            "numero_aves_vendidas_pollos": ["ap_k051233"],
            "numero_aves_vendidas_avestruces": ["ap_k051234"],
            "numero_aves_vendidas_pavos": ["ap_k051235"],
            "numero_aves_vendidas_codornices": ["ap_k051236"],

            "ventas_totales_gallinas_ponedoras": ["ap_vengapo"],
            "autoconsumo_total_gallinas_ponedoras": ["ap_autogapo"],

            "ventas_totales_gallinas_reproductoras": ["ap_vengarep"],
            "autoconsumo_total_gallinas_reproductoras": ["ap_autogarep"],

            "ventas_totales_pollos": ["ap_venpoypo"],
            "autoconsumo_total_pollos": ["ap_autopoypo"],

            "ventas_totales_avestruces": ["ap_venavest"],
            "autoconsumo_total_avestruces": ["ap_autoavest"],

            "ventas_totales_pavos": ["ap_venpavos"],
            "autoconsumo_total_pavos": ["ap_autopavos"],

            "ventas_totales_codornices": ["ap_vencodorn"],
            "autoconsumo_total_codornices": ["ap_autocodorn"],

            "total_existencia": ["avesp_existencia"],
            "total_ventas": ["avesp_ventas"],
            "total_autoconsumo": ["avesp_autoconsumo"],

            "factor_expansion": ["fact_exp_fin"],
        }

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
        return {
            "anio_encuesta": ["anio_encuesta"],
            "codigo_encuesta": ["cod_encuesta"],
            "vive_en_el_predio_la_persona_productora": [
                "cg_vive_predio_pr"
            ],
            "terrenos_dentro_del_segmento": [
                "cg_terredensm"
            ],
            "distancia_de_la_upa_a_la_vivienda": [
                "cg_dista_pre_viv"
            ],
            "sexo": [
                "cg_k100"
            ],
            "edad": [
                "cg_k101"
            ],
            "definicion_segun_cultura_y_costumbres": [
                "cg_se_define"
            ],
            "instruccion_formal": [
                "cg_k102"
            ],
            "seguro_social_campesino": [
                "cg_segsoccam"
            ],
            "dispone_de_computador": [
                "cg_dispo_comp",
                "cg_accesocomp"
            ],
            "dispone_de_telefono_inteligente": [
                "cg_dispo_tlfint"
            ],
            "dispone_de_internet": [
                "cg_dispo_internet",
                "cg_accesointer"
            ],
            "superficie_total": [
                "cg_superficie"
            ],
            "unidad_de_medida_de_los_terrenos": [
                "cg_unidadmedida"
            ],
            "superficie_total_en_hectareas": [
                "sup_ha"
            ],
            "rango_de_edad": [
                "edad_rango"
            ],
            "instruccion_formal_agrupada": [
                "instrucción"
            ],
            "rango_de_tamano_de_upa": [
                "grupo1"
            ],
            "definicion_de_productor": [
                "Productor"
            ],
            #2021
            "cedula_persona_responsable": [
                "cg_codcor"
            ],
            "region_sierra": [
                "ual_trs"
            ],
            "region_costa": [
                "ual_trc"
            ],
            "region_amazonia": [
                "ual_tro"
            ],
            "total_nacional": [
                "ual_tn"
            ],
            #2023
            "observacion_sobre_cedula": [
                "cg_obscedruc"
            ]
        }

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
        return {
            "tipo_fertilizante_organico_estiercoles": ["cp_tipo1_fo"],
            "descripcion_fertilizante_organico_estiercoles": ["cp_desc1_fo"],
            "tipo_fertilizante_organico_fermentados": ["cp_tipo2_fo"],
            "descripcion_fertilizante_organico_fermentados": ["cp_desc2_fo"],
            "tipo_fertilizante_organico_liquidos": ["cp_tipo3_fo"],
            "descripcion_fertilizante_organico_liquidos": ["cp_desc3_fo"],
            "cantidad_plaguicida_organico_litros": ["cp_litro_po"],
            "cantidad_plaguicida_organico_kilos": ["cp_kilo_po"],
            "cantidad_fertilizante_estiercoles_producido_finca": ["cp_estprofin_fo"],
            "cantidad_fertilizante_estiercoles_comprado": ["cp_estcompra_fo"],
            "cantidad_fertilizante_fermentado_producido_finca": ["cp_ferprofin_fo"],
            "cantidad_fertilizante_fermentado_comprado": ["cp_fercompra_fo"],
            "cantidad_fertilizante_liquido_producido_finca": ["cp_liqprofin_fo"],
            "cantidad_fertilizante_liquido_comprado": ["cp_liqcompra_fo"],
            "cantidad_plaguicida_organico_producido_finca": ["cp_profin_po"],
            "cantidad_plaguicida_organico_comprado": ["cp_compra_po"],
            "precio_compra_fertilizante_organico_liquido": ["cp_liqpreccom_fo"],
            "superficie_plantada_hectareas_calculada": ["cp_k409h"],
            "numero_de_linea": ["cp_numl"],
            "clave_de_cultivo_campo": ["rc_clacul","cp_clacul"],
            "numero_de_terreno": ["cp_numt","su_numt"],
            "condicion_de_cultivo_campo": ["cp_k404"],
            "orden_de_asociamiento": ["cp_k405"],
            "edad_de_la_plantacion_campo": ["cp_k406"],

            "distancia_entre_plantas_1": ["cp_distancia_1"],
            "distancia_entre_plantas_2": ["cp_distancia_2"],
            "semillas_de_mas_uso_campo": ["cp_k408","cp_k408r"],

            "superficie_plantada_hectareas": ["cp_k409ha","cpk409h","cp_k409"],
            "superficie_en_edad_productiva_hectareas": ["cp_k410ha","cp_k410h","cp_k410"],
            "superficie_cosechada_hectareas": ["cp_k411ha","cp_k411h","cp_k411"],
            "razon_de_perdida_de_superficie_campo": ["cp_k412","cp_k412r"],

            "cantidad_cosechada": ["cp_k416"],
            "nombre_de_la_unidad_de_cosecha": ["cp_k417"],
            "equivalencia_en_libras_de_la_unidad_cosechada": ["cp_k418"],
            "estado_primario_de_la_cosecha": ["cp_k420"],
            "afectacion_en_la_produccion": ["cp_afecta_prod"],

            "cantidad_vendida": ["cp_k422"],
            "nombre_de_la_unidad_de_venta": ["cp_k423"],
            "equivalencia_en_libras_de_la_unidad_vendida": ["cp_k424"],
            "estado_primario_de_la_venta": ["cp_k426"],
            "venta_mercado_nacional": ["cp_venmernac"],
            "venta_mercado_internacional": ["cp_venmerint"],
            "venta_destino_centro_de_acopio": ["cp_vencenacop"],

            "autoconsumo": ["cp_rdproven1","cp_rdpr1"],
            "almacenamiento": ["cp_rdproven2","cp_rdpr2"],
            "desperdicio": ["cp_rdproven3","cp_rdpr3"],
            "alimento_para_animales": ["cp_rdproven4","cp_rdpr4"],
            "semilla": ["cp_rdproven5","cp_rdpr5"],
            "otro_destino": ["cp_rdproven6","cp_rdpr6"],

            "sistema_de_drenaje": ["cp_sdrenaje"],
            "porcentaje_que_cubre_el_sistema_de_drenaje": ["cp_psdrenaje"],
            "uso_de_riego": ["cp_riego","cp_k413"],
            "superficie_regada_hectareas": ["cp_superf_regada_ha","cp_superf_regada"],
            "riego_surcos": ["cp_porc_surc"],
            "riego_aspersion": ["cp_porc_aspe"],
            "riego_microaspersion": ["cp_porc_micr"],
            "riego_goteo": ["cp_porc_gote"],
            "riego_nebulizacion": ["cp_porc_nebu"],
            "riego_otro": ["cp_porc_otro"],

            "uso_de_fertilizantes": ["cp_aferti","cp_k414"],
            "uso_de_fertilizantes_organicos": ["cp_forg"],

            "cantidad_de_fertilizante_organico_estiercoles": ["cp_cant1_fo"],
            "unidad_de_medida_estiercoles": ["cp_umed1_fo"],
            "cantidad_de_fertilizante_organico_fermentados": ["cp_cant2_fo"],
            "unidad_de_medida_fermentados": ["cp_umed2_fo"],
            "cantidad_de_fertilizante_organico_liquidos": ["cp_cant3_fo"],
            "unidad_de_medida_liquidos": ["cp_umed3_fo"],

            "uso_de_fertilizantes_quimicos": ["cp_fqui"],
            "cantidad_de_fertilizante_quimicos_npk": ["cp_cantidad_npk_fq"],
            "unidad_de_medida_quimicos_npk": ["cp_umed_npk_fq"],
            "cantidad_de_fertilizante_quimicos_nitrogenado": [
                "cp_cantidad_nit_fq"
            ],
            "unidad_de_medida_quimicos_nitrogenado": ["cp_umed_nit_fq"],
            "cantidad_de_fertilizante_quimicos_fosfatado": ["cp_cantidad_fq"],
            "unidad_de_medida_quimicos_fosfatado": ["cp_umed_fq"],
            "cantidad_de_fertilizante_quimicos_potasico": [
                "cp_cantidad_pot_fq"
            ],
            "unidad_de_medida_quimicos_potasico": ["cp_umed_pot_fq"],

            "uso_de_plaguicidas": ["cp_apliplagui","cp_k415","cp_afito"],
            "uso_de_plaguicidas_organicos": ["cp_porg"],
            "cantidad_de_plaguicida_organico": ["cp_cantidad_po"],
            "unidad_de_medida_plaguicida_organico": ["cp_umed_po"],

            "uso_de_plaguicidas_quimicos": ["cp_pqui"],

            "cantidad_de_plaguicida_quimicos_herbicida": [
                "cp_cantidad_her_pq"
            ],
            "unidad_de_medida_quimicos_herbicida": ["cp_umed_her_pq"],
            "color_de_la_etiqueta_herbicida": ["cp_color_her_pq"],

            "cantidad_de_plaguicida_quimicos_insecticida": [
                "cp_cantidad_ins_pq"
            ],
            "unidad_de_medida_quimicos_insecticida": ["cp_umed_ins_pq"],
            "color_etiqueta_insecticida": ["cp_color_ins_pq"],

            "cantidad_de_plaguicida_quimicos_fungicida": [
                "cp_cantidad_fun_pq"
            ],
            "unidad_de_medida_quimicos_fungicida": ["cp_umed_fun_pq"],
            "color_de_la_etiqueta_fungicida": ["cp_color_fun_pq"],

            "cantidad_de_plaguicida_quimicos_otros": ["cp_cantidad_pq"],
            "unidad_de_medida_quimicos_otros": ["cp_umed_pq"],
            "color_de_la_etiqueta_otros": ["cp_color_pq"],

            "trabajadores_ocasionales_contratados": ["cp_trabocacont","cp_totrabcon"],
            "trabajadores_familiares": ["cp_trabfami"],

            "clave_de_cultivo_publicacion": ["cp_nclavr"],
            "sierra": ["cp_trs"],
            "costa": ["cp_trc"],
            "amazonia": ["cp_tro"],
            "zona_no_delimitada": ["cp_znd","cp_tznd"],
            "total_nacional": ["cp_tn"],
            "produccion_toneladas_metricas": ["cp_prod"],
            "ventas_toneladas_metricas": ["ventas","cp_vent"],

            "superficie_total_perdida": ["superdida","cp_superdida"],
            "perdida_de_superficie_sequia": ["cp_sequia"],
            "perdida_de_superficie_helada": ["cp_helada"],
            "perdida_de_superficie_plagas": ["cp_plagas"],
            "perdida_de_superficie_enfermedades": ["cp_enfermedades"],
            "perdida_de_superficie_inundacion": ["cp_inundacion"],
            "perdida_de_superficie_otra": ["cp_otra"],

            "edad_de_la_superficie": ["cp_edad"],
            "superficie_con_edad_menor_a_10_anos": ["edad1"],
            "superficie_con_edad_de_10_a_20_anos": ["edad2"],
            "superficie_con_edad_mayor_a_20_anos": ["edad3"],

            "superficie_semilla_comun": ["cp_vcomún"],
            "superficie_semilla_mejorada": ["cp_vmejorada"],
            "superficie_semilla_hibrida_nacional": ["cp_vhibrinacio"],
            "superficie_semilla_hibrida_internacional": ["cp_vhibrinterna"],

            "superficie_con_riego": ["cp_sriego"],
            "superficie_con_fertilizantes": ["cp_sufertilizantes"],
            "superficie_con_fitosanitarios": ["cp_sufitosanitario"],
            "condicion_de_cultivo_publicacion": ["nuevacondicion","cp_nuevacondicion"],

            "factor_de_expansion": ["fact_exp_fin"],
            # 2016-2017: nueva clave técnica asignada al cultivo.
            "nueva_clave_de_cultivo": ["cp_nuevaclavecult"],

            # 2016-2022: factores usados para convertir la producción.
            "factor_de_conversion_fresco": ["cp_fconvf"],
            "factor_de_conversion_seco": ["cp_fconvs"],

            # 2017-2018: labores realizadas sobre el cultivo.
            "control_de_maleza": ["cp_control_maleza"],
            "poda": ["cp_poda"],
            "polinizacion": ["cp_polinizacion"],
            "proteccion_del_fruto": ["cp_prot_fruto"],

            # 2018-2021: protección o asistencia agrícola.
            "seguro_agricola": ["cp_seg_agri"],
            "kit_agricola_mag": ["cp_kits_agri"],

            # 2019: valor asociado al seguro agrícola.
            "valor_del_seguro_agricola": ["cp_valor_seg"],

            # 2019: compra de semillas.
            "cantidad_comprada_de_semilla": ["cp_cantcomsemi"],
            "unidad_de_medida_semilla_comprada": ["cp_umedidasemi"],
            "coste_por_unidad_de_semilla": ["cp_costounisemi"],

            # 2019 y 2024: precio medio de la unidad vendida.
            "precio_promedio_unidad": ["cp_preproumed"],

            # 2020: observaciones de otros cultivos permanentes.
            "observaciones_otros_cultivos": ["cp_obsotroscp"],

            # 2023: tipo concreto de abono utilizado.
            "tipo_de_abono_organico_solido": ["cp_abono_fo"],
            "tipo_de_abono_organico_liquido": ["cp_abono_liq"],
            "tipo_de_abono_quimico_npk": ["cp_abono_npk_fq"],
            "tipo_de_abono_quimico_nitrogenado": ["cp_abono_nit_fq"],
            "tipo_de_abono_quimico_fosfatado": ["cp_abono_fq"],
            "tipo_de_abono_quimico_potasico": ["cp_abono_pot_fq"],

            # 2024: desglose de trabajadores contratados por sexo.
            "trabajadores_contratados_hombres": ["cp_trahomcon"],
            "trabajadores_contratados_mujeres": ["cp_tramujcon"],
        }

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
        return {
            "tipo_fertilizante_organico_estiercoles": ["ct_tipo1_fo"],
            "descripcion_fertilizante_organico_estiercoles": ["ct_desc1_fo"],
            "tipo_fertilizante_organico_fermentados": ["ct_tipo2_fo"],
            "descripcion_fertilizante_organico_fermentados": ["ct_desc2_fo"],
            "tipo_fertilizante_organico_liquidos": ["ct_tipo3_fo"],
            "descripcion_fertilizante_organico_liquidos": ["ct_desc3_fo"],
            "cantidad_plaguicida_organico_litros": ["ct_litro_po"],
            "cantidad_plaguicida_organico_kilos": ["ct_kilo_po"],
            "cantidad_fertilizante_estiercoles_producido_finca": ["ct_estprofin_fo"],
            "cantidad_fertilizante_estiercoles_comprado": ["ct_estcompra_fo"],
            "cantidad_fertilizante_fermentado_producido_finca": ["ct_ferprofin_fo"],
            "cantidad_fertilizante_fermentado_comprado": ["ct_fercompra_fo"],
            "cantidad_fertilizante_liquido_producido_finca": ["ct_liqprofin_fo"],
            "cantidad_fertilizante_liquido_comprado": ["ct_liqcompra_fo"],
            "cantidad_plaguicida_organico_producido_finca": ["ct_profin_po"],
            "cantidad_plaguicida_organico_comprado": ["ct_compra_po"],
            "rotacion_de_cultivo": ["ct_rotacion", "CT_ROTACION"],
            "superficie_plantada_declarada": ["ct_k510"],
            "superficie_cosechada_declarada": ["ct_k511"],
            "superficie_regada_declarada": ["ct_superf_regada"],
            "factor_de_conversion_fresco": ["ct_fconf", "ct_fconvf"],
            "factor_de_conversion_seco": ["ct_fcons", "ct_fconvs"],
            "deshierbe": ["ct_deshierbe"],
            "aporque": ["ct_aporque"],
            "tutoreo": ["ct_tutoreo"],
            "nueva_clave_de_cultivo": ["ct_nuevaclavecult"],
            "porcentaje_semilla_anterior": ["ct_porsemant"],
            "cantidad_comprada_de_semilla": ["ct_cantsc"],
            "unidad_de_medida_semilla_comprada": ["ct_umedsc"],
            "coste_por_unidad_de_semilla": ["ct_cosunisc"],
            "precio_promedio_unidad": ["ct_preproumed"],
            "seguro_agricola": ["ct_seg_agri"],
            "kit_agricola_mag": ["ct_kits_agri"],
            "destino_despues_cosecha": ["ct_despcosecha"],
            "observaciones_preparacion_suelo": ["ct_obspresuelo"],
            "tipo_de_abono_organico_solido": ["ct_abono_fo"],
            "tipo_de_abono_organico_liquido": ["ct_abono_liq"],
            "tipo_de_abono_quimico_npk": ["ct_abono_npk_fq"],
            "tipo_de_abono_quimico_nitrogenado": ["ct_abono_nit_fq"],
            "tipo_de_abono_quimico_fosfatado": ["ct_abono_fq"],
            "tipo_de_abono_quimico_potasico": ["ct_abono_pot_fq"],
            "trabajadores_contratados_hombres": ["ct_trahomcon"],
            "trabajadores_contratados_mujeres": ["ct_tramujcon"],
            "uso_de_riego_declarado": ["ct_k513"],
            "ventas_toneladas_metricas_cultivo": ["ct_vent"],
            "superficie_perdida_cultivo": ["ct_superdida"],
            "razon_de_perdida_de_superficie_recodificada": ["ct_k512r"],
            "semillas_de_mas_uso_recodificadas": ["ct_k506r"],
            "numero_de_linea": ["ct_numl"],
            "clave_de_cultivo_campo": ["rc_clacul", "ct_clacul"],
            "numero_de_terreno": ["ct_numt", "su_numt"],
            "condicion_de_cultivo_campo": ["ct_k504"],
            "orden_de_asociamiento": ["ct_k505"],
            "preparacion_de_suelo": ["ct_prepa_suelo", "ct_prepara_suelo"],
            "semillas_de_mas_uso_campo": ["ct_k506"],

            "mes_de_siembra": ["ct_k507"],
            "ano_de_siembra": ["ct_k508"],
            "mes_de_cosecha": ["ct_k509"],

            "superficie_plantada_hectareas": ["ct_k510ha", "ct_k510h"],
            "superficie_cosechada_hectareas": ["ct_k511ha", "ct_k511h"],
            "razon_de_perdida_de_superficie_campo": ["ct_k512"],

            "cantidad_cosechada": ["ct_k516"],
            "nombre_de_la_unidad_de_cosecha": ["ct_k517"],
            "equivalencia_en_libras_de_la_unidad_cosechada": ["ct_k518"],
            "estado_primario_de_la_cosecha": ["ct_k520"],
            "afectacion_en_la_produccion": ["ct_afecta_prod"],

            "cantidad_vendida": ["ct_k522"],
            "nombre_de_la_unidad_de_venta": ["ct_k523"],
            "equivalencia_en_libras_de_la_unidad_vendida": ["ct_k524"],
            "estado_primario_de_la_venta": ["ct_k526"],
            "venta_mercado_nacional": ["ct_venmernac"],
            "venta_mercado_internacional": ["ct_venmerint"],
            "venta_destino_centro_de_acopio": ["ct_vencenacop"],

            "autoconsumo": ["ct_rdproven1", "ct_rdpr1"],
            "almacenamiento": ["ct_rdproven2", "ct_rdpr2"],
            "desperdicio": ["ct_rdproven3", "ct_rdpr3"],
            "alimento_para_animales": ["ct_rdproven4", "ct_rdpr4"],
            "semilla": ["ct_rdproven5", "ct_rdpr5"],
            "otro_destino": ["ct_rdproven6", "ct_rdpr6"],

            "sistema_de_drenaje": ["ct_sdrenaje"],
            "porcentaje_que_cubre_el_sistema_de_drenaje": [
                "ct_psdrenaje"
            ],
            "preparacion_del_suelo_utilizada": ["ct_presueuti"],
            "uso_de_riego": ["ct_riego"],
            "superficie_regada_hectareas": ["ct_superf_regada_ha"],
            "riego_surcos": ["ct_porc_surc"],
            "riego_aspersion": ["ct_porc_aspe"],
            "riego_microaspersion": ["ct_porc_micr"],
            "riego_goteo": ["ct_porc_gote"],
            "riego_nebulizacion": ["ct_porc_nebu"],
            "riego_otro": ["ct_porc_otro"],

            "uso_de_fertilizantes": ["ct_aferti", "ct_k514"],
            "uso_de_fertilizantes_organicos": ["ct_forg"],

            "cantidad_de_fertilizante_organico_estiercoles": [
                "ct_cant1_fo"
            ],
            "unidad_de_medida_estiercoles": ["ct_umed1_fo"],
            "cantidad_de_fertilizante_organico_fermentados": [
                "ct_cant2_fo"
            ],
            "unidad_de_medida_fermentados": ["ct_umed2_fo"],
            "cantidad_de_fertilizante_organico_liquidos": [
                "ct_cant3_fo"
            ],
            "unidad_de_medida_liquidos": ["ct_umed3_fo"],

            "uso_de_fertilizantes_quimicos": ["ct_fqui"],
            "cantidad_de_fertilizante_quimicos_npk": [
                "ct_cantidad_npk_fq"
            ],
            "unidad_de_medida_quimicos_npk": ["ct_umed_npk_fq"],
            "cantidad_de_fertilizante_quimicos_nitrogenado": [
                "ct_cantidad_nit_fq"
            ],
            "unidad_de_medida_quimicos_nitrogenado": [
                "ct_umed_nit_fq"
            ],
            "cantidad_de_fertilizante_quimicos_fosfatado": [
                "ct_cantidad_fq"
            ],
            "unidad_de_medida_quimicos_fosfatado": ["ct_umed_fq"],
            "cantidad_de_fertilizante_quimicos_potasico": [
                "ct_cantidad_pot_fq"
            ],
            "unidad_de_medida_quimicos_potasico": ["ct_umed_pot_fq"],

            "uso_de_plaguicidas": ["ct_apliplagui", "ct_k515", "ct_afito"],
            "uso_de_plaguicidas_organicos": ["ct_porg"],
            "cantidad_de_plaguicida_organico": ["ct_cantidad_po"],
            "unidad_de_medida_plaguicida_organico": ["ct_umed_po"],

            "uso_de_plaguicidas_quimicos": ["ct_pqui"],

            "cantidad_de_plaguicida_quimicos_herbicida": [
                "ct_cantidad_her_pq"
            ],
            "unidad_de_medida_quimicos_herbicida": [
                "ct_umed_her_pq"
            ],
            "color_de_la_etiqueta_herbicida": [
                "ct_color_her_pq"
            ],

            "cantidad_de_plaguicida_quimicos_insecticida": [
                "ct_cantidad_ins_pq"
            ],
            "unidad_de_medida_quimicos_insecticida": [
                "ct_umed_ins_pq"
            ],
            "color_etiqueta_insecticida": [
                "ct_color_ins_pq"
            ],

            "cantidad_de_plaguicida_quimicos_fungicida": [
                "ct_cantidad_fun_pq"
            ],
            "unidad_de_medida_quimicos_fungicida": [
                "ct_umed_fun_pq"
            ],
            "color_de_la_etiqueta_fungicida": [
                "ct_color_fun_pq"
            ],

            "cantidad_de_plaguicida_quimicos_otros": [
                "ct_cantidad_pq"
            ],
            "unidad_de_medida_quimicos_otros": ["ct_umed_pq"],
            "color_de_la_etiqueta_otros": ["ct_color_pq"],

            "trabajadores_ocasionales_contratados": [
                "ct_trabocacont"
            , "ct_totrabcon"],
            "trabajadores_familiares": ["ct_trabfami"],

            "piensa_sembrar_el_proximo_cuatrimestre": [
                "ct_piensasem_int"
            ],
            "superficie_intencion_siembra": [
                "ct_supersem_int"
            ],
            "superficie_intencion_siembra_hectareas": [
                "ct_supersemha_int"
            ],
            "mes_intencion_siembra": ["ct_messiem_int"],
            "condicion_cultivo_interna": ["ct_condcult_int"],
            "cultivo_intencion_siembra_1": [
                "ct_codcultiv1_int"
            ],
            "cultivo_intencion_siembra_2": [
                "ct_codcultiv2_int"
            ],

            "produccion_toneladas_metricas": ["ct_prod"],
            "clave_de_cultivo_publicacion": ["ct_nclavr"],

            "sierra": ["ct_trs"],
            "costa": ["ct_trc"],
            "amazonia": ["ct_tro"],
            "zona_no_delimitada": ["ct_znd", "ct_tznd"],
            "total_nacional": ["ct_tn"],

            "superficie_total_perdida": ["superdida"],
            "perdida_de_superficie_sequia": ["ct_sequia"],
            "perdida_de_superficie_helada": ["ct_helada"],
            "perdida_de_superficie_plagas": ["ct_plagas"],
            "perdida_de_superficie_enfermedades": [
                "ct_enfermedades"
            ],
            "perdida_de_superficie_inundacion": ["ct_inundacion"],
            "perdida_de_superficie_otra": ["ct_otra"],

            "superficie_semilla_comun": ["ct_secomun"],
            "superficie_semilla_mejorada": ["ct_semejorada"],
            "superficie_semilla_certificada": ["ct_secertificada"],
            "superficie_semilla_hibrida_nacional": [
                "ct_sehibrinac"
            ],
            "superficie_semilla_hibrida_internacional": [
                "ct_sehibrinter"
            ],

            "superficie_con_riego": ["ct_sriego"],
            "superficie_con_fertilizantes": ["su_fertilizada"],
            "superficie_con_fitosanitarios": ["su_plaguicidas"],

            "ventas_toneladas_metricas": ["Ventas"],
            "condicion_de_cultivo_publicacion": [
                "ct_nuevacondicion"
            ],
            "factor_de_expansion": ["fact_exp_fin"],
        }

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
        return {
            "superficie_declarada": ["eu_superficie"],
            "superficie_cuestionario": ["eu_sup_cuest"],
            "trabajadores_afiliados": ["eu_afiliados"],
            "superficie_hectareas": [
                "eu_superficie_ha"
            ],

            "total_trabajadores": [
                "eu_k1301"
            ],
            "total_hombres": [
                "eu_k1302"
            ],
            "total_mujeres": [
                "eu_k1303"
            ],

            "subtotal_categoria_1": [
                "eu_k1304"
            ],
            "hombres_categoria_1": [
                "eu_k1305"
            ],
            "mujeres_categoria_1": [
                "eu_k1306"
            ],

            "subtotal_categoria_2": [
                "eu_k1307"
            ],
            "hombres_categoria_2": [
                "eu_k1308"
            ],
            "mujeres_categoria_2": [
                "eu_k1309"
            ],

            "subtotal_categoria_3": [
                "eu_k1310"
            ],
            "hombres_categoria_3": [
                "eu_k1311"
            ],
            "mujeres_categoria_3": [
                "eu_k1312"
            ],

            "sierra": [
                "eu_trs"
            ],
            "costa": [
                "eu_trc"
            ],
            "amazonia": [
                "eu_tro"
            ],
            "zona_no_delimitada": [
                "eu_znd"
            , "eu_tznd"],

            "total_nacional": [
                "eu_tn"
            ],
            "factor_expansion": [
                "fact_exp_fin"
            ],
        }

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
        return {
            "tipo_fertilizante_organico_estiercoles": ["fp_tipo1_fo"],
            "descripcion_fertilizante_organico_estiercoles": ["fp_desc1_fo"],
            "tipo_fertilizante_organico_fermentados": ["fp_tipo2_fo"],
            "descripcion_fertilizante_organico_fermentados": ["fp_desc2_fo"],
            "tipo_fertilizante_organico_liquidos": ["fp_tipo3_fo"],
            "descripcion_fertilizante_organico_liquidos": ["fp_desc3_fo"],
            "cantidad_plaguicida_organico_litros": ["fp_litro_po"],
            "cantidad_plaguicida_organico_kilos": ["fp_kilo_po"],
            "cantidad_fertilizante_estiercoles_producido_finca": ["fp_estprofin_fo"],
            "cantidad_fertilizante_estiercoles_comprado": ["fp_estcompra_fo"],
            "cantidad_fertilizante_fermentado_producido_finca": ["fp_ferprofin_fo"],
            "cantidad_fertilizante_fermentado_comprado": ["fp_fercompra_fo"],
            "cantidad_fertilizante_liquido_producido_finca": ["fp_liqprofin_fo"],
            "cantidad_fertilizante_liquido_comprado": ["fp_liqcompra_fo"],
            "cantidad_plaguicida_organico_producido_finca": ["fp_profin_po"],
            "cantidad_plaguicida_organico_comprado": ["fp_compra_po"],
            "tipo_de_abono_organico_solido": ["fp_abono_fo"],
            "tipo_de_abono_organico_liquido": ["fp_abono_liq"],
            "tipo_de_abono_quimico_npk": ["fp_abono_npk_fq"],
            "tipo_de_abono_quimico_nitrogenado": ["fp_abono_nit_fq"],
            "tipo_de_abono_quimico_fosfatado": ["fp_abono_fq"],
            "tipo_de_abono_quimico_potasico": ["fp_abono_pot_fq"],
            "trabajadores_contratados_hombres": ["fp_trahomcon"],
            "trabajadores_contratados_mujeres": ["fp_tramujcon"],
            "superficie_sembrada_declarada": ["fp_k706"],
            "superficie_cosechada_declarada": ["fp_k707"],
            "superficie_regada_declarada": ["fp_superf_regada"],
            "control_de_maleza": ["fp_control_maleza"],
            "precio_compra_fertilizante_quimico": ["fp_preccom_fq"],
            "uso_de_riego_declarado": ["fp_riego_pc"],
            "numero_de_linea": ["fp_numl"],
            "clave_de_cultivo_campo": ["rc_clacul"],
            "numero_de_terreno": ["fp_numt", "su_numt"],
            "condicion_de_cultivo_campo": ["fp_k704"],
            "edad_de_la_plantacion": ["fp_k705"],
            "superficie_sembrada_hectareas": ["fp_k706ha", "fp_k706h"],
            "superficie_cosechada_hectareas": ["fp_k707ha", "fp_k707h"],
            "numero_total_de_plantas": ["fp_k708"],
            "numero_de_tallos_cortados": ["fp_k709"],
            "unidad_de_embalaje": ["fp_k710"],
            "numero_total_de_unidades_de_embalaje_vendidas": ["fp_k711"],
            "tallos_por_unidad_de_embalaje": ["fp_k712"],
            "ventas_mercado_nacional": ["fp_venmernac"],
            "ventas_mercado_internacional": ["fp_venmerint"],
            "preparacion_suelo": ["fp_prepasuelo"],
            "poda": ["fp_poda"],
            "tutoreo": ["fp_tutoreo"],
            "despunte": ["fp_despunte"],
            "uso_de_riego": ["fp_riego"],
            "superficie_regada_hectareas": ["fp_superf_regada_ha"],
            "riego_surcos": ["fp_porc_surc"],
            "riego_aspersion": ["fp_porc_aspe"],
            "riego_microaspersion": ["fp_porc_micr"],
            "riego_goteo": ["fp_porc_gote"],
            "riego_nebulizacion": ["fp_porc_nebu"],
            "riego_otro": ["fp_porc_otro"],
            "observaciones_metodo_riego": ["fp_obsmetrie"],
            "uso_de_fertilizantes": ["fp_aferti", "fp_ferti_pc"],
            "uso_de_fertilizantes_organicos": ["fp_forg"],
            "cantidad_de_fertilizante_organico_estiercoles": ["fp_cant1_fo"],
            "unidad_de_medida_estiercoles": ["fp_umed1_fo"],
            "cantidad_de_fertilizante_organico_fermentados": ["fp_cant2_fo"],
            "unidad_de_medida_fermentados": ["fp_umed2_fo"],
            "cantidad_de_fertilizante_organico_liquidos": ["fp_cant3_fo"],
            "unidad_de_medida_liquidos": ["fp_umed3_fo"],
            "uso_de_fertilizantes_quimicos": ["fp_fqui"],
            "cantidad_de_fertilizante_quimicos_npk": ["fp_cantidad_npk_fq"],
            "unidad_de_medida_quimicos_npk": ["fp_umed_npk_fq"],
            "cantidad_de_fertilizante_quimicos_nitrogenado": [
                "fp_cantidad_nit_fq"
            ],
            "unidad_de_medida_quimicos_nitrogenado": ["fp_umed_nit_fq"],
            "cantidad_de_fertilizante_quimicos_fosfatado": ["fp_cantidad_fq"],
            "unidad_de_medida_quimicos_fosfatado": ["fp_umed_fq"],
            "cantidad_de_fertilizante_quimicos_potasico": [
                "fp_cantidad_pot_fq"
            ],
            "unidad_de_medida_quimicos_potasico": ["fp_umed_pot_fq"],
            "uso_de_plaguicidas": ["fp_apliplagui", "fp_fitos_pc", "fp_afito"],
            "uso_de_plaguicidas_organicos": ["fp_porg"],
            "cantidad_de_plaguicida_organico": ["fp_cantidad_po"],
            "unidad_de_medida_plaguicida_organico": ["fp_umedida_po"],
            "uso_de_plaguicidas_quimicos": ["fp_pqui"],
            "cantidad_de_plaguicida_quimicos_herbicida": [
                "fp_cantidad_her_pq"
            ],
            "unidad_de_medida_quimicos_herbicida": ["fp_umed_her_pq"],
            "color_de_la_etiqueta_herbicida": ["fp_color_her_pq"],
            "cantidad_de_plaguicida_quimicos_insecticida": [
                "fp_cantidad_ins_pq"
            ],
            "unidad_de_medida_quimicos_insecticida": ["fp_umed_ins_pq"],
            "color_de_la_etiqueta_insecticida": ["fp_color_ins_pq"],
            "cantidad_de_plaguicida_quimicos_fungicida": [
                "fp_cantidad_fun_pq"
            ],
            "unidad_de_medida_quimicos_fungicida": ["fp_umed_fun_pq"],
            "color_de_la_etiqueta_fungicida": ["fp_color_fun_pq"],
            "cantidad_de_plaguicida_quimicos_otros": ["fp_cantidad_pq"],
            "unidad_de_medida_quimicos_otros": ["fp_umed_pq"],
            "color_de_la_etiqueta_otros": ["fp_color_pq"],
            "trabajadores_ocasionales_contratados": ["fp_totrabcont", "fp_totrabcon", "fp_trabocacont"],
            "trabajadores_familiares": ["fp_trabfami"],
            "clave_de_cultivo_publicacion": ["fp_clacu"],
            "ventas_full_tabaco": ["fp_full_tabaco"],
            "ventas_tabaco": ["fp_tabaco"],
            "ventas_bonche": ["fp_Bonche"],
            "ventas_bouquet": ["fp_Bouquet"],
            "total_nacional": ["fp_tn"],
            "factor_de_expansion": ["fact_exp_fin"],
        }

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
        return {
            "tipo_fertilizante_organico_estiercoles": ["ft_tipo1_fo"],
            "descripcion_fertilizante_organico_estiercoles": ["ft_desc1_fo"],
            "tipo_fertilizante_organico_fermentados": ["ft_tipo2_fo"],
            "descripcion_fertilizante_organico_fermentados": ["ft_desc2_fo"],
            "tipo_fertilizante_organico_liquidos": ["ft_tipo3_fo"],
            "descripcion_fertilizante_organico_liquidos": ["ft_desc3_fo"],
            "cantidad_plaguicida_organico_litros": ["ft_litro_po"],
            "cantidad_plaguicida_organico_kilos": ["ft_kilo_po"],
            "cantidad_fertilizante_estiercoles_producido_finca": ["ft_estprofin_fo"],
            "cantidad_fertilizante_estiercoles_comprado": ["ft_estcompra_fo"],
            "cantidad_fertilizante_fermentado_producido_finca": ["ft_ferprofin_fo"],
            "cantidad_fertilizante_fermentado_comprado": ["ft_fercompra_fo"],
            "cantidad_fertilizante_liquido_producido_finca": ["ft_liqprofin_fo"],
            "cantidad_fertilizante_liquido_comprado": ["ft_liqcompra_fo"],
            "cantidad_plaguicida_organico_producido_finca": ["ft_profin_po"],
            "cantidad_plaguicida_organico_comprado": ["ft_compra_po"],
            "tipo_de_abono_organico_solido": ["ft_abono_fo"],
            "tipo_de_abono_organico_liquido": ["ft_abono_liq"],
            "tipo_de_abono_quimico_npk": ["ft_abono_npk_fq"],
            "tipo_de_abono_quimico_nitrogenado": ["ft_abono_nit_fq"],
            "tipo_de_abono_quimico_fosfatado": ["ft_abono_fq"],
            "tipo_de_abono_quimico_potasico": ["ft_abono_pot_fq"],
            "trabajadores_contratados_hombres": ["ft_trahomcon"],
            "trabajadores_contratados_mujeres": ["ft_tramujcon"],
            "superficie_sembrada_declarada": ["ft_k720"],
            "superficie_cosechada_declarada": ["ft_k721"],
            "superficie_regada_declarada": ["ft_superf_regada"],
            "uso_de_riego_declarado": ["ft_riego_pc"],
            "numero_de_linea": ["ft_numl"],
            "clave_de_cultivo_campo": ["rc_clacul"],
            "numero_de_terreno": ["ft_numt", "su_numt"],
            "condicion_de_cultivo_campo": ["ft_k716"],
            "fecha_de_siembra_mes": ["ft_k717"],
            "fecha_de_siembra_ano": ["ft_k718"],
            "mes_de_cosecha": ["ft_k719"],
            "superficie_sembrada_hectareas": ["ft_k720ha", "ft_k720h"],
            "superficie_cosechada_hectareas": ["ft_k721ha", "ft_k721h"],
            "numero_total_de_plantas": ["ft_k722"],
            "numero_de_tallos_cortados": ["ft_k723"],
            "unidad_de_embalaje": ["ft_k724"],
            "numero_total_de_unidades_de_embalaje_vendidas": ["ft_k725"],
            "tallos_por_unidad_de_embalaje": ["ft_k726"],
            "ventas_mercado_nacional": ["ft_venmernac"],
            "ventas_mercado_internacional": ["ft_venmerint"],
            "preparacion_del_suelo": ["ft_prepara_suelo"],
            "poda": ["ft_poda"],
            "tutoreo": ["ft_tutoreo"],
            "despunte": ["ft_despunte"],
            "uso_de_riego": ["ft_riego"],
            "superficie_regada_hectareas": ["ft_superf_regada_ha"],
            "riego_surcos": ["ft_porc_surc"],
            "riego_aspersion": ["ft_porc_aspe"],
            "riego_microaspersion": ["ft_porc_micr"],
            "riego_goteo": ["ft_porc_gote"],
            "riego_nebulizacion": ["ft_porc_nebu"],
            "riego_otro": ["ft_porc_otro"],
            "uso_de_fertilizantes": ["ft_aferti", "ft_ferti_pc"],
            "uso_de_fertilizantes_organicos": ["ft_forg"],
            "cantidad_de_fertilizante_organico_estiercoles": [
                "ft_cant1_fo"
            ],
            "unidad_de_medida_estiercoles": ["ft_umed1_fo"],
            "cantidad_de_fertilizante_organico_fermentados": [
                "ft_cant2_fo"
            ],
            "unidad_de_medida_fermentados": ["ft_umed2_fo"],
            "cantidad_de_fertilizante_organico_liquidos": [
                "ft_cant3_fo"
            ],
            "unidad_de_medida_liquidos": ["ft_umed3_fo"],
            "uso_de_fertilizantes_quimicos": ["ft_fqui"],
            "cantidad_de_fertilizante_quimicos_npk": [
                "ft_cantidad_npk_fq"
            ],
            "unidad_de_medida_quimicos_npk": ["ft_umed_npk_fq"],
            "cantidad_de_fertilizante_quimicos_nitrogenado": [
                "ft_cantidad_nit_fq"
            ],
            "unidad_de_medida_quimicos_nitrogenado": [
                "ft_umed_nit_fq"
            ],
            "cantidad_de_fertilizante_quimicos_fosfatado": [
                "ft_cantidad_fq"
            ],
            "unidad_de_medida_quimicos_fosfatado": ["ft_umed_fq"],
            "cantidad_de_fertilizante_quimicos_potasico": [
                "ft_cantidad_pot_fq"
            ],
            "unidad_de_medida_quimicos_potasico": ["ft_umed_pot_fq"],
            "uso_de_plaguicidas": ["ft_apliplagui", "ft_fitos_pc", "ft_afito"],
            "uso_de_plaguicidas_organicos": ["ft_porg"],
            "cantidad_de_plaguicida_organico": ["ft_cantidad_po"],
            "unidad_de_medida_plaguicida_organico": ["ft_umed_po"],
            "uso_de_plaguicidas_quimicos": ["ft_pqui"],
            "cantidad_de_plaguicida_quimicos_herbicida": [
                "ft_cantidad_her_pq"
            ],
            "unidad_de_medida_quimicos_herbicida": ["ft_umed_her_pq"],
            "color_de_la_etiqueta_herbicida": ["ft_color_her_pq"],
            "cantidad_de_plaguicida_quimicos_insecticida": [
                "ft_cantidad_ins_pq"
            ],
            "unidad_de_medida_quimicos_insecticida": ["ft_umed_ins_pq"],
            "color_de_la_etiqueta_insecticida": ["ft_color_ins_pq"],
            "cantidad_de_plaguicida_quimicos_fungicida": [
                "ft_cantidad_fun_pq"
            ],
            "unidad_de_medida_quimicos_fungicida": ["ft_umed_fun_pq"],
            "color_de_la_etiqueta_fungicida": ["ft_color_fun_pq"],
            "cantidad_de_plaguicida_quimicos_otros": ["ft_cantidad_pq"],
            "unidad_de_medida_quimicos_otros": ["ft_umed_pq"],
            "color_de_la_etiqueta_otros": ["ft_color_pq"],
            "trabajadores_ocasionales_contratados": ["ft_trabocacont", "ft_totrabcon"],
            "trabajadores_familiares": ["ft_trabfami"],
            "clave_de_cultivo_publicacion": ["ft_clacu"],
            "ventas_full_tabaco": ["ft_full_tabaco"],
            "ventas_tabaco": ["ft_tabaco"],
            "ventas_bonche": ["ft_bonche"],
            "ventas_bouquet": ["ft_bouquet"],
            "total_nacional": ["ft_tn"],
            "factor_de_expansion": ["fact_exp_fin"],
        }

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
        return {
            "superficie_declarada": ["gv_superficie"],
            "superficie_cuestionario": ["gv_sup_cuest"],
            "numero_cabezas_k1004": ["gv_k1004"],
            "vendio_ganado": ["gv_k1010"],
            "total_ganado_vendido": ["gv_k1011"],
            "ganado_vendido_menor_6_meses": ["gv_k1012"],
            "ganado_vendido_mayor_6_meses": ["gv_k1013"],
            "total_anual_ganado": ["gv_totanio"],
            "total_anual_ganado_menor_6_meses": ["gv_men6mta", "gv_ta_menosde6"],
            "total_anual_ganado_mayor_6_meses": ["gv_mas6mta", "gv_ta_masde6"],
            "superficie_hectareas": ["gv_superficie_ha"],
            "total_ganado": ["gv_k1001"],
            "ganado_menor_6_meses": ["gv_k1002"],
            "ganado_mayor_6_meses": ["gv_k1003"],
            "sierra": ["gv_trs"],
            "costa": ["gv_trc"],
            "amazonia": ["gv_tro"],
            "zona_no_delimitada": ["gv_znd", "gv_tznd"],
            "total_nacional": ["gv_tn"],
            "factor_expansion": ["fact_exp_fin"],
        }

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
        return {
            "superficie_declarada": ["gp_superficie"],
            "superficie_cuestionario": ["gp_sup_cuest"],
            "numero_cabezas_k906": ["gp_k906"],
            "tipo_crianza": ["gp_tipo_crianza"],
            "numero_cabezas_vendidas": ["gp_k911"],
            "ganado_vendido_menor_2_meses": ["gp_k912"],
            "ganado_vendido_mayor_2_meses": ["gp_k913"],
            "destino_ganado_vendido": ["gp_destino_cabven"],
            "factor_expansion_anual": ["fact_exp_fin_año"],
            "superficie_hectareas": ["gp_superficie_ha"],
            
            # Resumen Anual Ganado (Totales Anuales)
            "total_anual_ganado": ["gp_totanio_ntp"],
            "total_anual_ganado_menor_2_meses": ["gp_totanio_men2m"],
            "total_anual_ganado_mayor_2_meses": ["gp_totanio_mas2m"],
            
            # Inventario Actual
            "total_ganado_actual": ["gp_k901"],
            "ganado_menor_2_meses": ["gp_k902"],
            "ganado_mayor_2_meses": ["gp_k903"],
            
            # Detalle por Raza
            "total_ganado_por_raza": ["gp_total_por_raza"],
            "ganado_de_raza_pura": ["gp_deraza"],
            "ganado_mestizo": ["gp_mestizo"],
            "ganado_criollo": ["gp_criollo"],
            
            # Reproducción
            "total_ganado_destinado_reproduccion": ["gp_k907"],
            "machos_reproductores": ["gp_k904"],
            "hembras_reproductoras": ["gp_k905"],
            "forma_de_reproduccion": ["gp_forma_repro"],
            
            # Alimentación (Porcentajes)
            "porcentaje_alimento_comun": ["gp_porc_alimento"],
            "porcentaje_sobrealimentacion": ["gp_porc_sobrealimentacion"],
            "porcentaje_desechos": ["gp_porc_desechos"],
            
            # Sanidad y Manejo
            "aplico_vacuna": ["gp_aplico_vacuna"],
            "entidad_que_vacuno": ["gp_entidad_vacuno"],
            "es_plantel_porcino": ["gp_plantporci"],
            "control_de_enfermedades": ["gp_controlenf"],
            
            # Ventas
            "total_ganado_vendido": ["gp_k910"],
            
            # Clasificación por Región
            "sierra": ["gp_trs"],
            "costa": ["gp_trc"],
            "amazonia": ["gp_tro"],
            "zona_no_delimitada": ["gp_znd", "gp_tznd"],
            
            # Variables Estadísticas
            "total_nacional": ["gp_tn"],
            "factor_de_expansion": ["fact_exp_fin"],
        }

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
        return {
            "superficie_declarada": ["gl_superficie"],
            "superficie_cuestionario": ["gl_sup_cuest"],
            "superficie_crianza_ganado_declarada": ["gl_supcrianza"],
            "observaciones_otra_raza": ["gl_obs_oraza"],
            "superficie_hectareas": ["gl_superficie_ha"],
            "superficie_crianza_ganado_hectareas": ["gl_supcrianza_ha"],
            
            "terneros_machos_y_hembras": ["gl_ntmyh_ta", "gl_tmhtanio"],
            "total_machos_al_ano": ["gl_totmachos_ta", "gl_submtanio"],
            "total_terneros_al_ano": ["gl_terneros_ta", "gl_terntanio"],
            "total_toretes_al_ano": ["gl_toretes_ta", "gl_toretanio"],
            "total_toros_al_ano": ["gl_toros_ta", "gl_torotanio"],
            "total_hembras_al_ano": ["gl_tothembras_ta", "gl_subhtanio"],
            "total_terneras_al_ano": ["gl_terneras_ta", "gl_ternerasta"],
            "total_vaconas_al_ano": ["gl_vaconas_ta", "gl_vaconasta"],
            "total_vacas_al_ano": ["gl_vacas_ta", "gl_vacasta"],
            
            "inventario_machos_y_hembras": ["gl_k801"],
            "inventario_total_machos": ["gl_totmachos"],
            "inventario_terneros": ["gl_k802"],
            "inventario_toretes": ["gl_k803"],
            "inventario_toros": ["gl_k804"],
            "inventario_total_hembras": ["gl_tothembras"],
            "inventario_terneras": ["gl_k805"],
            "inventario_vaconas": ["gl_k806"],
            "inventario_vacas": ["gl_k807"],
            "total_ganado": ["gl_k808"],
            
            "total_ganado_propio": ["gl_k809"],
            "ganado_propio_leche": ["gl_propleche"],
            "ganado_propio_carne": ["gl_propcarne"],
            "ganado_propio_doble_proposito": ["gl_propdoblep"],
            
            "total_ganado_ajeno": ["gl_k810"],
            "ganado_ajeno_leche": ["gl_ajenleche"],
            "ganado_ajeno_carne": ["gl_ajencarne"],
            "ganado_ajeno_doble_proposito": ["gl_ajendoblep"],
            "ganado_ajeno_no_sabe": ["gl_ajennosabe"],
            
            "total_machos_hembras_raza": ["gl_totmh_raza"],
            "ganado_brown_swiss": ["gl_brown_raza"],
            "ganado_brahman": ["gl_brahman_raza"],
            "ganado_holstein": ["gl_holstein_raza"],
            "ganado_jersey": ["gl_jersey_raza"],
            "ganado_girolando": ["gl_girolando_raza"],
            "ganado_gyr": ["gl_gyr_raza"],
            "ganado_charolains": ["gl_charolains_raza"],
            "ganado_angus": ["gl_angus_raza"],
            "ganado_mestizo": ["gl_mestizos_raza"],
            "ganado_criollo": ["gl_criollos_raza"],
            "ganado_otra_raza": ["gl_otro_raza"],
            
            "vacunacion_agrocalidad": ["gl_vacuna"],
            "ganado_vacunado": ["gl_numvacunado"],
            "principal_enfermedad": ["gl_prinenfe"],
            "ganado_enfermo": ["gl_numenfermo"],
            "control_de_enfermedades": ["gl_controlenf"],
            "aplico_otra_vacuna": ["gl_aplico_otra_vacuna"],
            "entidad_que_vacuno": ["gl_entidad_vacuno"],
            
            "servicios_veterinarios_reproduccion": ["gl_svreproduc"],
            "servicios_veterinarios_procedimientos_quirurgicos": ["gl_svprocquir"],
            "servicios_veterinarios_medicina_preventiva_vacunas": ["gl_svmedprevac"],
            "servicios_veterinarios_medicina_preventiva_parasitos": ["gl_svmedprevparas"],
            "servicios_veterinarios_aplicacion_hormonas": ["gl_svaplihormo"],
            "servicios_veterinarios_otro_tipo": ["gl_svotrotipo"],
            "servicios_veterinarios_otro_descripcion": ["gl_svotrodescr"],
            
            "alimentacion_pasto": ["gl_porc_pasto"],
            "alimentacion_sobrealimento": ["gl_porc_sobrealimento"],
            
            "ganado_destinado_a_la_reproduccion": ["gl_numtotal_repro"],
            "machos_destinados_a_la_reproduccion": ["gl_nummachos_reprod"],
            "hembras_destinadas_a_la_reproduccion": ["gl_numhembras_reprod"],
            "reproduccion_de_ganado": ["gl_reprod_ganado"],
            "forma_de_reproduccion_del_ganado": ["gl_formas_repro"],
            "vacas_prenadas": ["gl_numprenadas"],
            
            "ordeno_vacas": ["gl_k811"],
            "vacas_ordenadas": ["gl_k812"],
            "vacas_ajenas_ordenadas": ["gl_vacajeord"],
            "litros_de_leche_propio": ["gl_k813"],
            "litros_de_leche_ajeno": ["gl_litlecvacaje"],
            "sistema_de_ordeno": ["gl_sistema_ordenio"],
            
            "venta_de_leche": ["gl_k814"],
            "destino_centro_de_acopio": ["GL_DESCENACOP"],
            "destino_a_la_industria": ["GL_DESINDUS"],
            "destino_otro": ["GL_DESOTRO"],
            "consumo_de_leche": ["gl_k815"],
            "alimentacion_al_balde": ["gl_k816"],
            "procesada_en_los_terrenos": ["gl_k817"],
            "perdida_o_desperdicio_de_leche": ["gl_perdidespe"],
            "destinada_a_otros_fines": ["gl_k818"],
            "venta_de_litro_de_leche": ["gl_litlecven"],
            
            "sierra": ["gl_trs"],
            "costa": ["gl_trc"],
            "amazonia": ["gl_tro"],
            "zona_no_delimitada": ["gl_znd", "gl_tznd"],
            
            "total_nacional": ["gl_tn"],
            "total_vacas_ordenadas": ["vacas_ordenadas"],
            "total_litros_de_leche": ["litros_ordeñados"],
            "factor_de_expansion": ["fact_exp_fin"],
        }
    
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
        return {
            "numero_de_linea": ["vm_numl"],
            "superficie_hectareas": ["superficie_ha", "vm_sup_ha"],
            "superficie_cuestionario": ["vm_sup_cuest"],
            "destino_ganado_vendido": ["pf_c8_destino_cabven"],
            "machos_y_hembras": ["vm_k821"],
            "terneros": ["vm_k822"],
            "toretes": ["vm_k823"],
            "toros": ["vm_k824"],
            "terneras": ["vm_k825"],
            "vaconas": ["vm_k826"],
            "vacas": ["vm_k827"],
            "sierra": ["vm_trs"],
            "costa": ["vm_trc"],
            "amazonia": ["vm_tro"],
            "zona_no_delimitada": ["vm_znd", "vm_tznd"],
            "total_nacional": ["vm_tn"],
            "total_nacidos_vivos": ["va_nacidos"],
            "subtotal_machos": ["vm_subtmachos"],
            "subtotal_hembras": ["vm_subthembras"],
            "total_de_machos_y_hembras": ["TOTAL"],
            "factor_de_expansion": ["fact_exp_fin"],
        }
    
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
        return {
            "superficie_declarada": ["oe_superficie"],
            "superficie_cuestionario": ["oe_sup_cuest"],
            "superficie_hectareas": ["oe_superficie_ha"],
            "ganado_asnal": ["oe_k1101"],
            "ganado_caballar": ["oe_k1102"],
            "ganado_mular": ["oe_k1103"],
            "ganado_caprino": ["oe_k1104"],
            "sierra": ["oe_trs"],
            "costa": ["oe_trc"],
            "amazonia": ["oe_tro"],
            "zona_no_delimitada": ["oe_znd", "oe_tznd"],
            "total_nacional": ["oe_tn"],
            "factor_de_expansion": ["fact_exp_fin"],
        }
    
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
        return {
            "tipo_fertilizante_organico_estiercoles": ["cp_tipo1_fo"],
            "descripcion_fertilizante_organico_estiercoles": ["cp_desc1_fo"],
            "tipo_fertilizante_organico_fermentados": ["cp_tipo2_fo"],
            "descripcion_fertilizante_organico_fermentados": ["cp_desc2_fo"],
            "tipo_fertilizante_organico_liquidos": ["cp_tipo3_fo"],
            "descripcion_fertilizante_organico_liquidos": ["cp_desc3_fo"],
            "cantidad_plaguicida_organico_litros": ["cp_litro_po"],
            "cantidad_plaguicida_organico_kilos": ["cp_kilo_po"],
            "cantidad_fertilizante_estiercoles_producido_finca": ["cp_estprofin_fo"],
            "cantidad_fertilizante_estiercoles_comprado": ["cp_estcompra_fo"],
            "cantidad_fertilizante_fermentado_producido_finca": ["cp_ferprofin_fo"],
            "cantidad_fertilizante_fermentado_comprado": ["cp_fercompra_fo"],
            "cantidad_fertilizante_liquido_producido_finca": ["cp_liqprofin_fo"],
            "cantidad_fertilizante_liquido_comprado": ["cp_liqcompra_fo"],
            "cantidad_plaguicida_organico_producido_finca": ["cp_profin_po"],
            "cantidad_plaguicida_organico_comprado": ["cp_compra_po"],
            "tipo_de_abono_organico_solido": ["cp_abono_fo"],
            "tipo_de_abono_organico_liquido": ["cp_abono_liq"],
            "tipo_de_abono_quimico_npk": ["cp_abono_npk_fq"],
            "tipo_de_abono_quimico_nitrogenado": ["cp_abono_nit_fq"],
            "tipo_de_abono_quimico_fosfatado": ["cp_abono_fq"],
            "tipo_de_abono_quimico_potasico": ["cp_abono_pot_fq"],
            "trabajadores_contratados_hombres": ["cp_trahomcon"],
            "trabajadores_contratados_mujeres": ["cp_tramujcon"],
            "orden_de_asociamiento": ["cp_k405"],
            "edad_de_la_plantacion_campo": ["cp_k406"],
            "distancia_entre_plantas_1": ["cp_distancia_1"],
            "distancia_entre_plantas_2": ["cp_distancia_2"],
            "semillas_de_mas_uso_campo": ["cp_k408"],
            "superficie_en_edad_productiva_hectareas": ["cp_k410ha", "cp_k410h"],
            "superficie_cosechada_hectareas": ["cp_k411ha", "cp_k411h"],
            "razon_de_perdida_de_superficie_campo": ["cp_k412"],
            "cantidad_cosechada": ["cp_k416"],
            "nombre_de_la_unidad_de_cosecha": ["cp_k417"],
            "equivalencia_en_libras_de_la_unidad_cosechada": ["cp_k418"],
            "estado_primario_de_la_cosecha": ["cp_k420"],
            "cantidad_vendida": ["cp_k422"],
            "nombre_de_la_unidad_de_venta": ["cp_k423"],
            "equivalencia_en_libras_de_la_unidad_vendida": ["cp_k424"],
            "estado_primario_de_la_venta": ["cp_k426"],
            "autoconsumo": ["cp_rdpr1"],
            "almacenamiento": ["cp_rdpr2"],
            "desperdicio": ["cp_rdpr3"],
            "alimento_para_animales": ["cp_rdpr4"],
            "semilla": ["cp_rdpr5"],
            "otro_destino": ["cp_rdpr6"],
            "total_nacional": ["cp_tn"],
            "produccion_toneladas_metricas": ["cp_prod"],
            "ventas_toneladas_metricas": ["cp_vent"],
            "superficie_total_perdida": ["cp_superdida"],
            "perdida_de_superficie_sequia": ["cp_sequia"],
            "perdida_de_superficie_helada": ["cp_helada"],
            "perdida_de_superficie_plagas": ["cp_plagas"],
            "perdida_de_superficie_enfermedades": ["cp_enfermedades"],
            "perdida_de_superficie_inundacion": ["cp_inundacion"],
            "perdida_de_superficie_otra": ["cp_otra"],
            "edad_de_la_superficie": ["cp_edad"],
            "superficie_con_edad_menor_a_10_anos": ["edad1"],
            "superficie_con_edad_de_10_a_20_anos": ["edad2"],
            "superficie_con_edad_mayor_a_20_anos": ["edad3"],
            "superficie_semilla_comun": ["cp_vcomún"],
            "superficie_semilla_mejorada": ["cp_vmejorada"],
            "superficie_semilla_hibrida_nacional": ["cp_vhibrinacio"],
            "superficie_semilla_hibrida_internacional": ["cp_vhibrinterna"],
            "superficie_con_riego": ["cp_sriego"],
            "superficie_con_fertilizantes": ["cp_sufertilizantes"],
            "superficie_con_fitosanitarios": ["cp_sufitosanitario"],
            "condicion_de_cultivo_publicacion": ["nuevacondicion", "cp_nuevacondicion"],
            "nueva_clave_de_cultivo": ["cp_nuevaclavecult"],
            "factor_de_conversion_fresco": ["cp_fconvf"],
            "factor_de_conversion_seco": ["cp_fconvs"],
            "control_de_maleza": ["cp_control_maleza"],
            "poda": ["cp_poda"],
            "polinizacion": ["cp_polinizacion"],
            "proteccion_del_fruto": ["cp_prot_fruto"],
            "seguro_agricola": ["cp_seg_agri"],
            "kit_agricola_mag": ["cp_kits_agri"],
            "cantidad_comprada_de_semilla": ["cp_cantcomsemi"],
            "unidad_de_medida_semilla_comprada": ["cp_umedidasemi"],
            "superficie_plantada_declarada": ["cp_k409"],
            "superficie_en_edad_productiva_declarada": ["cp_k410"],
            "superficie_cosechada_declarada": ["cp_k411"],
            "semillas_de_mas_uso_recodificadas": ["cp_k408r"],
            "superficie_perdida_publicacion": ["superdida"],
            "codigo_pasto_raygrass": ["Raygrass"],
            "precio_compra_fertilizante_quimico_npk": ["cp_preccom_npk_fq"],
            "precio_compra_fertilizante_quimico_fosfatado": ["cp_preccom_fos_fq"],
            "uso_de_riego_declarado": ["cp_k413"],
            "superficie_regada_declarada": ["cp_superf_regada"],
            "numero_de_linea": ["cp_numl"],
            "clave_de_cultivo_campo": ["rc_clacul", "cp_clacul"],
            "numero_de_terreno": ["cp_numt", "su_numt"],
            "condicion_de_cultivo_campo": ["cp_k404"],
            "superficie_plantada_hectareas": ["cp_k409ha", "cp_k409h"],
            
            "sistema_de_drenaje": ["cp_sdrenaje"],
            "porcentaje_cubre_sistema_drenaje": ["cp_psdrenaje"],
            
            "uso_de_riego": ["cp_riego"],
            "superficie_regada_hectareas": ["cp_superf_regada_ha"],
            "riego_surcos_porcentaje": ["cp_porc_surc"],
            "riego_aspersion_porcentaje": ["cp_porc_aspe"],
            "riego_microaspersion_porcentaje": ["cp_porc_micr"],
            "riego_goteo_porcentaje": ["cp_porc_gote"],
            "riego_nebulizacion_porcentaje": ["cp_porc_nebu"],
            "riego_otro_porcentaje": ["cp_porc_otro"],
            
            "uso_de_fertilizantes": ["cp_aferti", "cp_k414"],
            "uso_de_fertilizantes_organicos": ["cp_forg"],
            
            "cantidad_de_fertilizante_organico_estiercoles": ["cp_cant1_fo"],
            "unidad_de_medida_estiercoles": ["cp_umed1_fo"],
            
            "cantidad_de_fertilizante_organico_fermentados": ["cp_cant2_fo"],
            "unidad_de_medida_fermentados": ["cp_umed2_fo"],
            
            "cantidad_de_fertilizante_organico_liquidos": ["cp_cant3_fo"],
            "unidad_de_medida_liquidos": ["cp_umed3_fo"],
            
            "uso_de_fertilizantes_quimicos": ["cp_fqui"],
            
            "cantidad_de_fertilizante_quimicos_npk": ["cp_cantidad_npk_fq"],
            "unidad_de_medida_quimicos_npk": ["cp_umed_npk_fq"],
            
            "cantidad_de_fertilizante_quimicos_nitrogenado": ["cp_cantidad_nit_fq"],
            "unidad_de_medida_quimicos_nitrogenado": ["cp_umed_nit_fq"],
            
            "cantidad_de_fertilizante_quimicos_fosfatado": ["cp_cantidad_fq"],
            "unidad_de_medida_quimicos_fosfatado": ["cp_umed_fq"],
            
            "cantidad_de_fertilizante_quimicos_potasico": ["cp_cantidad_pot_fq"],
            "unidad_de_medida_quimicos_potasico": ["cp_umed_pot_fq"],
            
            "uso_de_plaguicidas": ["cp_apliplagui", "cp_k415", "cp_afito"],
            "uso_de_plaguicidas_organicos": ["cp_porg"],
            
            "cantidad_de_plaguicida_organico": ["cp_cantidad_po"],
            "unidad_de_medida_plaguicida_organico": ["cp_umed_po"],
            
            "uso_de_plaguicidas_quimicos": ["cp_pqui"],
            
            "cantidad_de_plaguicida_quimico_herbicida": ["cp_cantidad_her_pq"],
            "unidad_de_medida_quimico_herbicida": ["cp_umed_her_pq"],
            "color_de_etiqueta_herbicida": ["cp_color_her_pq"],
            
            "cantidad_de_plaguicida_quimico_insecticida": ["cp_cantidad_ins_pq"],
            "unidad_de_medida_quimico_insecticida": ["cp_umed_ins_pq"],
            "color_de_etiqueta_insecticida": ["cp_color_ins_pq"],
            
            "cantidad_de_plaguicida_quimico_fungicida": ["cp_cantidad_fun_pq"],
            "unidad_de_medida_quimico_fungicida": ["cp_umed_fun_pq"],
            "color_de_etiqueta_fungicida": ["cp_color_fun_pq"],
            
            "cantidad_de_plaguicida_quimico_otros": ["cp_cantidad_pq"],
            "unidad_de_medida_quimico_otros": ["cp_umed_pq"],
            "color_de_etiqueta_otros": ["cp_color_pq"],
            
            "trabajadores_ocasionales_contratados": ["cp_trabocacont", "cp_totrabcon"],
            "trabajadores_familiares": ["cp_trabfami"],
            
            "clave_de_cultivo_publicacion": ["pc_nclavr", "cp_nclavr"],
            "sierra": ["pc_trs", "cp_trs"],
            "costa": ["pc_trc", "cp_trc"],
            "amazonia": ["pc_tro", "cp_tro"],
            "zona_no_delimitada": ["pc_znd", "cp_tznd", "pc_tznd"],
            
            "codigo_pasto_brachiaria": ["Brachiaria"],
            "codigo_pasto_gramalote": ["Gramalote"],
            "codigo_pasto_miel": ["Pasto_miel"],
            "codigo_pasto_saboya": ["Saboya"],
            "codigo_pasto_otros": ["Otros_pastos"],
            "codigo_pasto_mixto": ["Pasto_mixto"],
            
            "total_nacional_cadena": ["pc_tn"],
            "total_nacional_numerico": ["Total"],
            "factor_de_expansion": ["fact_exp_fin"],
        }
    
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
        return {
            "uso_cultivos_permanentes_declarado": ["us_k301"],
            "uso_cultivos_transitorios_declarado": ["us_k302"],
            "uso_barbecho_declarado": ["us_k303"],
            "uso_descanso_declarado": ["us_k304"],
            "uso_pastos_cultivados_declarado": ["us_k305"],
            "uso_pastos_naturales_declarado": ["us_k306"],
            "uso_paramos_declarado": ["us_k307"],
            "uso_montes_y_bosques_naturales_declarado": ["us_k308"],
            "uso_bosques_artificiales_declarado": ["us_k309"],
            "uso_otros_usos_declarado": ["us_k310"],
            "superficie_total_declarada": ["us_k311"],
            "superficie_total_us_hectareas": ["us_k311h"],
            "uso_cultivos_transitorios_y_barbechos_declarado": ["transito"],
            "uso_montes_y_bosques_declarado": ["Montes"],
            "limites_terreno": ["su_limites"],
            "uso_cultivos_permanentes_hectareas_calculadas": ["us_k301h"],
            "uso_descanso_hectareas_calculadas": ["us_k304h"],
            "uso_pastos_cultivados_hectareas_calculadas": ["us_k305h"],
            "uso_pastos_naturales_hectareas_calculadas": ["us_k306h"],
            "uso_paramos_hectareas_calculadas": ["us_k307h"],
            "uso_otros_usos_hectareas_calculadas": ["us_k310h"],
            "uso_cultivos_transitorios_y_barbechos_hectareas_calculadas": ["transiha"],
            "uso_montes_y_bosques_hectareas_calculadas": ["montesha"],
            "uso_montes_y_bosques_naturales_hectareas_calculadas": ["us_k308h"],
            "numero_de_linea": ["su_numl", "us_numl", "SU_NUML"],
            "clave_de_cultivo_campo": ["rc_clacul", "RC_CLACUL"],
            "numero_de_terreno": ["su_numt", "us_numt", "SU_NUMT"],
            "superficie_hectareas": ["su_k202ha", "SU_K202HA"],
            "categoria": ["su_categoria", "SU_CATEGORIA"],
            "forma_de_tenencia": ["su_tenencia", "SU_TENENCIA"],
            "sierra": ["ual_trs", "us_trs"],
            "costa": ["ual_trc", "us_trc"],
            "amazonia": ["ual_tro", "us_tro"],
            "zona_no_delimitada": ["ual_znd", "us_tznd"],
            "uso_cultivos_permanentes_hectareas": ["us_k301ha"],
            "uso_cultivos_transitorios_hectareas": ["us_k302ha", "us_k302h"],
            "uso_barbecho_hectareas": ["us_k303ha", "us_k303h"],
            "uso_descanso_hectareas": ["us_k304ha"],
            "uso_pastos_cultivados_hectareas": ["us_k305ha"],
            "uso_pastos_naturales_hectareas": ["us_k306ha"],
            "uso_paramos_hectareas": ["us_k307ha"],
            "uso_montes_y_bosques_naturales_hectareas": ["us_k308ha"],
            "uso_bosques_artificiales_hectareas": ["us_k309ha", "us_k309h"],
            "uso_otros_usos_hectareas": ["us_k310ha"],
            "uso_cultivos_transitorios_y_barbechos_hectareas": ["us_transiha"],
            "uso_montes_y_bosques_hectareas": ["us_montesha"],
            "superficie_total": ["supertotal"],
            "total_nacional_cadena": ["ual_tn", "us_tn"],
            "factor_de_expansion": ["fact_exp_fin"],
        }
    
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
        return {
            "ventas_machos_menores_6_meses_camal": ["vgo_mmen6m_c"],
            "ventas_machos_menores_6_meses_feria": ["vgo_mmen6m_f"],
            "ventas_machos_menores_6_meses_intermediario": ["vgo_mmen6m_i"],
            "peso_venta_machos_menores_6_meses": ["vgo_mmen6mpeso", "vgov_pepmmen6m"],
            "unidad_medida_machos_menores_6_meses": ["vgo_mmen6mumed", "vgov_umemmen6m"],
            "ventas_machos_mayores_6_meses_camal": ["vgo_mmas6m_c"],
            "ventas_machos_mayores_6_meses_feria": ["vgo_mmas6m_f"],
            "ventas_machos_mayores_6_meses_intermediario": ["vgo_mmas6m_i"],
            "peso_venta_machos_mayores_6_meses": ["vgo_mmas6mpeso", "vgov_pepmmay6m"],
            "unidad_medida_machos_mayores_6_meses": ["vgo_mmas6mumed", "vgov_umemmay6m"],
            "ventas_hembras_menores_6_meses_camal": ["vgo_hmen6m_c"],
            "ventas_hembras_menores_6_meses_feria": ["vgo_hmen6m_f"],
            "ventas_hembras_menores_6_meses_intermediario": ["vgo_hmen6m_i"],
            "peso_venta_hembras_menores_6_meses": ["vgo_hmen6mpeso", "vgov_pephmen6m"],
            "unidad_medida_hembras_menores_6_meses": ["vgo_hmen6mumed", "vgov_umehmen6m"],
            "ventas_hembras_mayores_6_meses_camal": ["vgo_hmas6m_c"],
            "ventas_hembras_mayores_6_meses_feria": ["vgo_hmas6m_f"],
            "ventas_hembras_mayores_6_meses_intermediario": ["vgo_hmas6m_i"],
            "peso_venta_hembras_mayores_6_meses": ["vgo_hmas6mpeso", "vgov_pephmay6m"],
            "unidad_medida_hembras_mayores_6_meses": ["vgo_hmas6mumed", "vgov_umehmay6m"],
            "total_sacrificados": ["vgo_totsacrif"],
            "total_machos_y_hembras_vendidos": ["vgov_tmacthem"],
            "machos_menores_6_meses": ["vgo_ncventmamen6mes", "vgo_mmen6mtotven", "vgov_ncmmen6m"],
            "machos_mayores_6_meses": ["vgo_ncventmamas6mes", "vgo_mmas6mtotven", "vgov_ncmmay6m"],
            "hembras_menores_6_meses": ["vgo_ncventhemmen6mes", "vgo_hmen6mtotven", "vgov_nchmen6m"],
            "hembras_mayores_6_meses": ["vgo_ncventhemmas6mes", "vgo_hmas6mtotven", "vgov_nchmay6m"],
            "sierra": ["vm_trs"],
            "costa": ["vm_trc"],
            "amazonia": ["vm_tro"],
            "zona_no_delimitada": ["vm_znd"],
            "total_nacional": ["vm_tn"],
            "total_venta_menores": ["vm6m"],
            "total_venta_mayores": ["vmy6m"],
            "total_venta": ["TOTAL"],
            "factor_de_expansion": ["fact_exp_fin"],
        }
    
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
        return {
            "ventas_machos_menores_2_meses_camal": ["vgp_mmen2m_c"],
            "ventas_machos_menores_2_meses_feria": ["vgp_mmen2m_f"],
            "ventas_machos_menores_2_meses_intermediario": ["vgp_mmen2m_i"],
            "peso_venta_machos_menores_2_meses": ["vgp_mmen2mpeso", "vgp_pepmmen2m"],
            "unidad_medida_machos_menores_2_meses": ["vgp_mmen2mumed", "vgp_umemmen2m"],
            "ventas_machos_mayores_2_meses_camal": ["vgp_mmas2m_c"],
            "ventas_machos_mayores_2_meses_feria": ["vgp_mmas2m_f"],
            "ventas_machos_mayores_2_meses_intermediario": ["vgp_mmas2m_i"],
            "peso_venta_machos_mayores_2_meses": ["vgp_mmas2mpeso", "vgp_pepmmay2m"],
            "unidad_medida_machos_mayores_2_meses": ["vgp_mmas2mumed", "vgp_umemmay2m"],
            "ventas_hembras_menores_2_meses_camal": ["vgp_hmen2m_c"],
            "ventas_hembras_menores_2_meses_feria": ["vgp_hmen2m_f"],
            "ventas_hembras_menores_2_meses_intermediario": ["vgp_hmen2m_i"],
            "peso_venta_hembras_menores_2_meses": ["vgp_hmen2mpeso", "vgp_pephmen2m"],
            "unidad_medida_hembras_menores_2_meses": ["vgp_hmen2mumed", "vgp_umehmen2m"],
            "ventas_hembras_mayores_2_meses_camal": ["vgp_hmas2m_c"],
            "ventas_hembras_mayores_2_meses_feria": ["vgp_hmas2m_f"],
            "ventas_hembras_mayores_2_meses_intermediario": ["vgp_hmas2m_i"],
            "peso_venta_hembras_mayores_2_meses": ["vgp_hmas2mpeso", "vgp_pephmay2m"],
            "unidad_medida_hembras_mayores_2_meses": ["vgp_hmas2mumed", "vgp_umehmay2m"],
            "factor_expansion_ventas": ["fact_exp_fin_1"],
            "total_machos_y_hembras_vendidos": ["vgp_tmacthem"],
            "ventas_machos_menores_2_meses": ["vgp_ncventmamen2mes", "vgp_mmen2mtotven", "vgp_ncmmen2m"],
            "ventas_machos_mayores_2_meses": ["vgp_ncventmamay2mes", "vgp_mmas2mtotven", "vgp_ncmmay2m"],
            "ventas_hembras_menores_2_meses": ["vgp_ncventhemmen2mes", "vgp_hmen2mtotven", "vgp_nchmen2m"],
            "ventas_hembras_mayores_2_meses": ["vgp_ncventhemay2mes", "vgp_hmas2mtotven", "vgp_nchmay2m"],
            "total_sacrificados": ["vgp_totsacrif"],
            "total_venta_menores": ["ventasm2m"],
            "total_venta_mayores": ["ventasmy2m"],
            "total_venta_general": ["TOTAL"],
            "sierra": ["vm_trs"],
            "costa": ["vm_trc"],
            "amazonia": ["vm_tro"],
            "zona_no_delimitada": ["vm_znd"],
            "total_nacional": ["vm_tn"],
            "factor_de_expansion": ["fact_exp_fin"],
        }
    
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
        return {
            # --- 1. Terneros ---
            "ventas_terneros_camal": ["vgv_ncterneros_c"],
            "ventas_terneros_feria": ["vgv_ncterneros_f"],
            "ventas_terneros_intermediario": ["vgv_ncterneros_i"],
            "ventas_terneros": [
                "vgv_ntgv_terneros",  # 2018, 2019
                "vgv_ncmterne",       # 2020-2024
            ],
            "precio_venta_terneros": ["vgv_prvmterne"],
            "peso_venta_terneros": [
                "vgv_pesov_terneros", # 2019
                "vgv_pevmterne",      # 2020-2023
            ],
            "unidad_medida_terneros": [
                "vgv_umed_terneros",  # 2019
                "vgv_ummterne",       # 2020-2023
            ],

            # --- 2. Toretes ---
            "ventas_toretes_camal": ["vgv_nctoretes_c"],
            "ventas_toretes_feria": ["vgv_nctoretes_f"],
            "ventas_toretes_intermediario": ["vgv_nctoretes_i"],
            "ventas_toretes": [
                "vgv_ntgv_toretes",   # 2018, 2019
                "vgv_ncmtoret",       # 2020-2024
            ],
            "precio_venta_toretes": ["vgv_prvmtoret"],
            "peso_venta_toretes": [
                "vgv_pesv_toretes",   # 2019
                "vgv_pevmtoret",      # 2020-2023
            ],
            "unidad_medida_toretes": [
                "vgv_umed_toretes",   # 2019
                "vgv_ummtoret",       # 2020-2023
            ],

            # --- 3. Toros ---
            "ventas_toros_camal": ["vgv_nctoros_c"],
            "ventas_toros_feria": ["vgv_nctoros_f"],
            "ventas_toros_intermediario": ["vgv_nctoros_i"],
            "ventas_toros": [
                "vgv_ntgv_toros",     # 2018, 2019
                "vgv_ncmtoros",       # 2020-2024
            ],
            "precio_venta_toros": ["vgv_prvmtoros"],
            "peso_venta_toros": [
                "vgv_pesv_toros",     # 2019
                "vgv_pevmtoros",      # 2020-2023
            ],
            "unidad_medida_toros": [
                "vgv_umed_toros",     # 2019
                "vgv_ummtoros",       # 2020-2023
            ],

            # --- 4. Terneras ---
            "ventas_terneras_camal": ["vgv_ncterneras_c"],
            "ventas_terneras_feria": ["vgv_ncterneras_f"],
            "ventas_terneras_intermediario": ["vgv_ncterneras_i"],
            "ventas_terneras": [
                "vgv_ntgv_terneras",  # 2018, 2019
                "vgv_nchterne",       # 2020-2024
            ],
            "precio_venta_terneras": ["vgv_prvhterne"],
            "peso_venta_terneras": [
                "vgv_pesv_terneras",  # 2019
                "vgv_pevhterne",      # 2020-2023
            ],
            "unidad_medida_terneras": [
                "vgv_umed_terneras",  # 2019
                "vgv_umhterne",       # 2020-2023
            ],

            # --- 5. Vaconas ---
            "ventas_vaconas_camal": ["vgv_ncvaconas_c"],
            "ventas_vaconas_feria": ["vgv_ncvaconas_f"],
            "ventas_vaconas_intermediario": ["vgv_ncvaconas_i"],
            "ventas_vaconas": [
                "vgv_ntgv_vaconas",   # 2018, 2019
                "vgv_nchvacon",       # 2020-2024
            ],
            "precio_venta_vaconas": ["vgv_prvhvacon"],
            "peso_venta_vaconas": [
                "vgv_pesv_vaconas",   # 2019
                "vgv_pevhvacon",      # 2020-2023
            ],
            "unidad_medida_vaconas": [
                "vgv_umed_vaconas",   # 2019
                "vgv_umhvacon",       # 2020-2023
            ],

            # --- 6. Vacas ---
            "ventas_vacas_camal": ["vgv_ncvacas_c"],
            "ventas_vacas_feria": ["vgv_ncvacas_f"],
            "ventas_vacas_intermediario": ["vgv_ncvacas_i"],
            "ventas_vacas": [
                "vgv_ntgv_vacas",     # 2018, 2019
                "vgv_nchvacas",       # 2020-2024
            ],
            "precio_venta_vacas": ["vgv_prvhvacas"],
            "peso_venta_vacas": [
                "vgv_pesv_vacas",     # 2019
                "vgv_pevhvacas",      # 2020-2023
            ],
            "unidad_medida_vacas": [
                "vgv_umed_vacas",     # 2019
                "vgv_umhvacas",       # 2020-2023
            ],

            # --- 7. Totales y Subtotales ---
            "subtotal_ventas_machos": ["subtotal_machos"],
            "subtotal_ventas_hembras": ["subtotal_hembras"],
            "total_machos_y_hembras_vendidos": [
                "TOTAL",
                "vgv_totmahe",        # 2020-2023
            ],

            # --- 8. Regiones ---
            "sierra": ["vm_trs"],
            "costa": ["vm_trc"],
            "amazonia": ["vm_tro"],
            "zona_no_delimitada": ["vm_znd"],
            "total_nacional": ["vm_tn"],

            # --- 9. Factor de expansión ---
            "factor_de_expansion": ["fact_exp_fin"],
        }

    def get_atributos_incoherentes():
        return ["total_nacional"]