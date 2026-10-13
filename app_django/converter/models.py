from django.db import models
from django.utils.safestring import mark_safe
from django.core.validators import MinValueValidator, MaxValueValidator
from .functions import get_all_models

class Log(models.Model):
    fecha = models.DateTimeField(auto_now_add = True)
    tipo = models.CharField(max_length=10)
    mensaje = models.CharField(max_length=255)

class WatchFolder(models.Model):
    ruta = models.CharField(max_length = 255, verbose_name= "Ruta")
    nombre = models.CharField(max_length = 25, verbose_name= "Nombre watch folder")

class Parametro(models.Model):
    modelo = models.CharField(max_length=255, choices=get_all_models,verbose_name = "Modelo al que referencia")
    display = models.JSONField(default = dict)
    filtros = models.JSONField(default = dict, help_text=mark_safe(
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
    identificador = models.ForeignKey(Identificador, null = False,  on_delete = models.DO_NOTHING)
    anyo = models.IntegerField(verbose_name= "Año" , validators= [MinValueValidator(1),MaxValueValidator(9999)], null=True)

    numero_terreno = models.IntegerField(validators = [MinValueValidator(1), MaxValueValidator(150)], null = True)
    numero_linea = models.IntegerField(validators = [MinValueValidator(1), MaxValueValidator(15)], null = True)
    clave_cultivo = models.CharField(max_length = 100, null = True)
    numero_arboles = models.IntegerField(validators = [MinValueValidator(1), MaxValueValidator(99999)], null = True)
    cantidad_cosechada = models.FloatField(validators = [MinValueValidator(1), MaxValueValidator(99999999.99)], null = True)
    nombre_unidad_cosecha = models.CharField(max_length = 100, null = True)
    libras_unidad_cosecha = models.FloatField(validators = [MinValueValidator(1), MaxValueValidator(2200.00)], null = True)
    estado_primario_cosecha = models.CharField(max_length = 100, null = True)
    cantidad_vendida = models.FloatField(validators = [MinValueValidator(0), MaxValueValidator(999999999,99)], null = True)
    nombre_unidad_venta = models.CharField(max_length = 100, null = True)
    libras_unidad_venta = models.FloatField(validators = [MinValueValidator(1), MaxValueValidator(2200.00)], null = True)
    estado_primario_venta = models.CharField(max_length = 100, null = True)
    autoconsumo = models.FloatField(validators = [MinValueValidator(0), MaxValueValidator(999999999,99)], null = True)
    clave_cultivo_publicacion = models.CharField(max_length = 200, null = True)
    produccion_tm = models.IntegerField(max_length = 8, null = True)
    #atributos de otro años
    #2016
    claves_cultivo_un_solo_estado_primario = models.IntegerField(verbose_name="Claves de cultivos en un solo estado primario", null=True)
    superficie_total_terrenos = models.IntegerField(verbose_name="Superficie total de los terrenos", null= True)
    #2024
    ventas_ton_metricas_ac = models.IntegerField(verbose_name="Ventas toneladas métricas ac", null=True)
    ventas_ton_metricas_int = models.IntegerField(verbose_name="Ventas toneladas métricas int", null=True)
    #
    ventas_totales = models.FloatField(validators = [MinValueValidator(0), MaxValueValidator(999999999,99)], null = True)
    total_nacional = models.FloatField(validators = [MinValueValidator(0), MaxValueValidator(999999999,99)], null = True)
    factor_expansion = models.FloatField(max_length = 18, null = True)

    def get_atributos_incoherentes():
        return ["total_nacional"]

    def get_lista_alias():
        return {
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
    identificador = models.ForeignKey(Identificador, null = False,  on_delete = models.DO_NOTHING)
    anyo = models.IntegerField(verbose_name= "Año" , validators= [MinValueValidator(1),MaxValueValidator(9999)], null=True)
    
    # Existencia de Aves de Campo
    existencia_gallos_gallinas = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(1000)],null=True)
    existencia_pollos_pollitas = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(1000)],null=True)
    existencia_patos = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(1000)],null=True)
    existencia_pavos = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(1000)],null=True)

    # Ventas y Consumo
    consumo_aves_campo = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(2)],null=True)
    
    ventas_gallos_gallinas = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(1000)],null=True)
    ventas_pollos_pollitas = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(1000)],null=True)
    ventas_patos = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(1000)],null=True)
    ventas_pavos = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(1000)],null=True)
    
    autoconsumo_gallos = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(1000)],null=True)
    autoconsumo_pollos = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(1000)],null=True)
    autoconsumo_patos = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(1000)],null=True)
    autoconsumo_pavos = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(1000)],null=True)

    # Producción de Huevos
    produccion_destinos_huevos = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(2)],null=True)
    produccion_huevos = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(1500)],null=True)
    autoconsumo_huevos = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(1500)],null=True)
    ventas_huevos = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(1500)],null=True)
    otros_destinos_huevos = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(1500)],null=True)

    # Variables de Región
    region_sierra = models.CharField(max_length=20,null=True)
    region_costa = models.CharField(max_length=20,null=True)
    region_amazonia = models.CharField(max_length=20,null=True)
    zona_no_delimitada = models.CharField(max_length=20,null=True)
    
    # Totales y Agrupaciones (Sin rango específico definido en el Excel, se permiten nulos/en blanco si el dato puede faltar)
    total_nacional = models.IntegerField(null=True, blank=True)
    total_general = models.IntegerField(null=True, blank=True)
    
    ventas_totales_gallos = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(1000)],null=True)
    autoconsumo_totales_gallos = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(1000)],null=True)
    
    ventas_totales_pollos = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(1000)],null=True)
    autoconsumo_totales_pollos = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(1000)],null=True)
    
    ventas_totales_patos = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(1000)],null=True)
    autoconsumo_totales_patos = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(1000)],null=True)
    
    ventas_totales_pavos = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(1000)],null=True)
    autoconsumo_totales_pavos = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(1000)],null=True)
    
    total_existencia_aves = models.IntegerField(null=True, blank=True)
    total_ventas_aves = models.IntegerField(null=True, blank=True)
    total_autoconsumo_aves = models.IntegerField(null=True, blank=True)
    
    # Variable Estadística
    factor_expansion = models.FloatField(null=True, blank=True)

    def get_atributos_incoherentes():
        return ["total_nacional","total_existencia_aves","total_ventas_aves","total_autoconsumo_aves"]
    
    def get_lista_alias():
        return {
            "existencia_gallos_gallinas": ["ac_k1201"],
            "existencia_pollos_pollitas": ["ac_k1202"],
            "existencia_patos": ["ac_k1203"],
            "existencia_pavos": ["ac_k1204"],
            "consumo_aves_campo": ["ac_k1210","ac_k0210"],
            "ventas_gallos_gallinas": ["ac_k021211"],
            "ventas_pollos_pollitas": ["ac_k021212"],
            "ventas_patos": ["ac_k021213"],
            "ventas_pavos": ["ac_k021214"],
            "autoconsumo_gallos": ["ac_cons_gallos","ac_k021211"],
            "autoconsumo_pollos": ["ac_cons_pollitos","ac_k021212"],
            "autoconsumo_patos": ["ac_cons_patos","ac_k021213"],
            "autoconsumo_pavos": ["ac_cons_pavos","ac_k021214"],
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
    identificador = models.ForeignKey(
        Identificador,
        null=False,
        on_delete=models.DO_NOTHING,
    )
    anyo = models.IntegerField(verbose_name= "Año" , validators= [MinValueValidator(1),MaxValueValidator(9999)], null=True)

    # Posición 6: Actividad
    actividad_plantel = models.CharField(
        max_length= 25,
        null=True,
        blank=True,
    )

    # Posiciones 7-12: Capacidad instalada
    capacidad_gallinas_ponedoras = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(10000000)],
        null=True,
        blank=True,
    )
    capacidad_gallinas_reproductoras = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(10000000)],
        null=True,
        blank=True,
    )
    capacidad_pollos = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(10000000)],
        null=True,
        blank=True,
    )
    capacidad_avestruces = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(10000000)],
        null=True,
        blank=True,
    )
    capacidad_pavos = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(10000000)],
        null=True,
        blank=True,
    )
    capacidad_codornices = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(10000000)],
        null=True,
        blank=True,
    )

    # Posiciones 13-18: Existencia
    existencia_gallinas_ponedoras = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(10000000)],
        null=True,
        blank=True,
    )
    existencia_gallinas_reproductoras = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(10000000)],
        null=True,
        blank=True,
    )
    existencia_pollos = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(10000000)],
        null=True,
        blank=True,
    )
    existencia_avestruces = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(10000000)],
        null=True,
        blank=True,
    )
    existencia_pavos = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(10000000)],
        null=True,
        blank=True,
    )
    existencia_codornices = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(10000000)],
        null=True,
        blank=True,
    )

    # Posiciones 19-24: Total anual
    total_anual_gallinas_ponedoras = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(10000000)],
        null=True,
        blank=True,
    )
    total_anual_gallinas_reproductoras = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(10000000)],
        null=True,
        blank=True,
    )
    total_anual_pollos = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(10000000)],
        null=True,
        blank=True,
    )
    total_anual_avestruces = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(10000000)],
        null=True,
        blank=True,
    )
    total_anual_pavos = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(10000000)],
        null=True,
        blank=True,
    )
    total_anual_codornices = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(10000000)],
        null=True,
        blank=True,
    )

    # Posición 25: Vendió o consumió aves
    vendio_o_consumio_aves = models.BooleanField(
        verbose_name="Vendió y/o consumió aves de planteles",
        null=True,
        blank=True,
    )

    # Posiciones 26-31: Autoconsumo declarado
    autoconsumo_gallinas_ponedoras = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(50000)],
        null=True,
        blank=True,
    )
    autoconsumo_gallinas_reproductoras = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(50000)],
        null=True,
        blank=True,
    )
    autoconsumo_pollos = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(50000)],
        null=True,
        blank=True,
    )
    autoconsumo_avestruces = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(10000)],
        null=True,
        blank=True,
    )
    autoconsumo_pavos = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(10000)],
        null=True,
        blank=True,
    )
    autoconsumo_codornices = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(10000)],
        null=True,
        blank=True,
    )

    # Posiciones 32-37: Ventas de aves faenadas
    ventas_carne_gallinas_ponedoras = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(40000000)],
        null=True,
        blank=True,
    )
    ventas_carne_gallinas_reproductoras = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(40000000)],
        null=True,
        blank=True,
    )
    ventas_carne_pollos = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(40000000)],
        null=True,
        blank=True,
    )
    ventas_carne_avestruces = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(100000)],
        null=True,
        blank=True,
    )
    ventas_carne_pavos = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(100000)],
        null=True,
        blank=True,
    )
    ventas_carne_codornices = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(100000)],
        null=True,
        blank=True,
    )

    # Posiciones 38-43: Ventas de aves en pie
    ventas_pie_gallinas_ponedoras = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(40000000)],
        null=True,
        blank=True,
    )
    ventas_pie_gallinas_reproductoras = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(40000000)],
        null=True,
        blank=True,
    )
    ventas_pie_pollos = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(40000000)],
        null=True,
        blank=True,
    )
    ventas_pie_avestruces = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(100000)],
        null=True,
        blank=True,
    )
    ventas_pie_pavos = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(100000)],
        null=True,
        blank=True,
    )
    ventas_pie_codornices = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(100000)],
        null=True,
        blank=True,
    )

    # Posiciones 44-49: Producción de huevos
    hubo_produccion_huevos_aves = models.BooleanField(
        verbose_name=(
            "Hubo producción, autoconsumo, ventas y otros destinos "
            "de huevos"
        ),
        null=True,
        blank=True,
    )
    produccion_huevos = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(3000000)],
        null=True,
        blank=True,
    )
    autoconsumo_huevos = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(3000000)],
        null=True,
        blank=True,
    )
    ventas_huevos = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(3000000)],
        null=True,
        blank=True,
    )
    otros_destinos_huevos = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(3000000)],
        null=True,
        blank=True,
    )
    meses_recoge_huevos = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(3000000)],
        null=True,
        blank=True,
    )

    # Posiciones 50-54: Producción de huevos de codorniz
    hubo_produccion_huevos_codorniz = models.BooleanField(
        verbose_name=(
            "Hubo producción, autoconsumo, ventas y otros destinos "
            "de huevos de codorniz"
        ),
        null=True,
        blank=True,
    )
    produccion_huevos_codorniz = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(3000000)],
        null=True,
        blank=True,
    )
    autoconsumo_huevos_codorniz = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(3000000)],
        null=True,
        blank=True,
    )
    ventas_huevos_codorniz = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(3000000)],
        null=True,
        blank=True,
    )
    otros_destinos_huevos_codorniz = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(3000000)],
        null=True,
        blank=True,
    )

    # Posiciones 55-56: Vacunación y enfermedades
    aplico_vacunacion = models.BooleanField(
        verbose_name="Vacunación",
        null=True,
        blank=True,
    )
    principal_enfermedad = models.CharField(
        max_length= 50,
        null=True,
        blank=True,
    )

    # Posiciones 57-60: Región
    region_sierra = models.CharField(
        max_length=20,
        null=True,
        blank=True,
    )
    region_costa = models.CharField(
        max_length=20,
        null=True,
        blank=True,
    )
    region_amazonia = models.CharField(
        max_length=20,
        null=True,
        blank=True,
    )
    zona_no_delimitada = models.CharField(
        max_length=20,
        null=True,
        blank=True,
    )

    # Posiciones 61-62: Totales generales
    total_nacional = models.FloatField(
        validators=[
            MinValueValidator(1),
            MaxValueValidator(999999.99),
        ],
        null=True,
        blank=True,
    )
    total_aves = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(10000000)],
        null=True,
        blank=True,
    )

    # Posiciones 63-68: Número total de aves vendidas
    numero_aves_vendidas_gallinas_ponedoras = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(40000000)],
        null=True,
        blank=True,
    )
    numero_aves_vendidas_gallinas_reproductoras = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(40000000)],
        null=True,
        blank=True,
    )
    numero_aves_vendidas_pollos = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(40000000)],
        null=True,
        blank=True,
    )
    numero_aves_vendidas_avestruces = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(40000000)],
        null=True,
        blank=True,
    )
    numero_aves_vendidas_pavos = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(40000000)],
        null=True,
        blank=True,
    )
    numero_aves_vendidas_codornices = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(40000000)],
        null=True,
        blank=True,
    )

    # Posiciones 69-80: Ventas y autoconsumo totales
    ventas_totales_gallinas_ponedoras = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(40000000)],
        null=True,
        blank=True,
    )
    autoconsumo_total_gallinas_ponedoras = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(40000000)],
        null=True,
        blank=True,
    )
    ventas_totales_gallinas_reproductoras = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(40000000)],
        null=True,
        blank=True,
    )
    autoconsumo_total_gallinas_reproductoras = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(40000000)],
        null=True,
        blank=True,
    )
    ventas_totales_pollos = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(40000000)],
        null=True,
        blank=True,
    )
    autoconsumo_total_pollos = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(40000000)],
        null=True,
        blank=True,
    )
    ventas_totales_avestruces = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(40000000)],
        null=True,
        blank=True,
    )
    autoconsumo_total_avestruces = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(40000000)],
        null=True,
        blank=True,
    )
    ventas_totales_pavos = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(40000000)],
        null=True,
        blank=True,
    )
    autoconsumo_total_pavos = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(40000000)],
        null=True,
        blank=True,
    )
    ventas_totales_codornices = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(40000000)],
        null=True,
        blank=True,
    )
    autoconsumo_total_codornices = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(40000000)],
        null=True,
        blank=True,
    )

    # Posiciones 81-83: Totales
    total_existencia = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(10000000)],
        null=True,
        blank=True,
    )
    total_ventas = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(40000000)],
        null=True,
        blank=True,
    )
    total_autoconsumo = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(40000000)],
        null=True,
        blank=True,
    )

    # Posición 84: Factor de expansión
    factor_expansion = models.FloatField(
        null=True,
        blank=True,
    )

    def get_atributos_incoherentes():
        return ["total_nacional","total_existencia","total_ventas","total_autoconsumo"]
    
    def get_lista_alias():
        return {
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
            "zona_no_delimitada": ["ap_znd"],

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
    identificador = models.ForeignKey(Identificador, null = False,  on_delete = models.DO_NOTHING)
    anyo = models.IntegerField(verbose_name= "Año" , validators= [MinValueValidator(1),MaxValueValidator(9999)], null=True)

    # Características del Productor / UPA (Rango 1 a 2 convertido a Boolean)
    vive_en_el_predio_la_persona_productora = models.BooleanField(
        verbose_name='Vive en el predio la persona productora', null=True, blank=True
    )
    terrenos_dentro_del_segmento = models.BooleanField(
        verbose_name='Terrenos dentro del segmento', null=True, blank=True
    )
    
    # Distancia
    distancia_de_la_upa_a_la_vivienda = models.FloatField(
        validators=[MinValueValidator(0.01), MaxValueValidator(999.99)],
        verbose_name='Distancia de la UPA a la vivienda'
    )

    # Demografía del Productor
    sexo = models.CharField(
        max_length= 6, verbose_name='Sexo', help_text="1: Opción A, 2: Opción B (Ej. 1:Hombre, 2:Mujer)", null=True, blank=True
    )
    edad = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(99)],
        verbose_name='Edad'
    )
    rango_de_edad = models.CharField(
        max_length=50,
        verbose_name='Rango de edad'
    )
    
    # Opciones de Catálogo (Rango extendido o especial)
    definicion_segun_cultura_y_costumbres = models.CharField(
        max_length=30,
        verbose_name='Definición según cultura y costumbres'
    )
    instruccion_formal = models.CharField(
        max_length=30,
        verbose_name='Instrucción formal (catálogo completo)'
    )
    instruccion_formal_agrupada = models.CharField(
        max_length=30,
        verbose_name='Instrucción formal (agrupada)'
    )

    # Servicios y Equipamiento (Rango 1 a 2 convertido a Boolean)
    seguro_social_campesino = models.BooleanField(
        verbose_name='Seguro social campesino', null=True, blank=True
    )
    dispone_de_computador = models.BooleanField(
        verbose_name='Dispone de computador', null=True, blank=True
    )
    dispone_de_telefono_inteligente = models.BooleanField(
        verbose_name='Dispone de telefono inteligente', null=True, blank=True
    )
    dispone_de_internet = models.BooleanField(
        verbose_name='Dispone de internet', null=True, blank=True
    )

    # Datos de Superficie
    superficie_total = models.FloatField(
        validators=[MinValueValidator(0.01), MaxValueValidator(9999999.99)],
        verbose_name='Superficie total',
        null=True, blank=True
    )
    unidad_de_medida_de_los_terrenos = models.CharField(
        max_length=30,
        verbose_name='Unidad de medida de los terrenos',
        null=True, blank=True
    )
    superficie_total_en_hectareas = models.FloatField(
        validators=[MinValueValidator(0.01), MaxValueValidator(9999999.99)],
        verbose_name='Superficie total en hectareas',
        null=True, blank=True
    )

    # Clasificaciones Generales
    rango_de_tamano_de_upa = models.CharField(
        max_length=50, verbose_name='Rango de Tamaño de UPA', null=True, blank=True
    )
    definicion_de_productor = models.BooleanField(
        verbose_name='Definición de productor', null=True, blank=True
    )

    #atributos nuevos
    #2021
    cedula_persona_responsable = models.IntegerField(verbose_name="Cédula o RUC de la persona Productora o Responsable",null=True,blank=True)
    region_sierra = models.CharField(
        max_length=20,
        null=True,
        blank=True,
    )
    region_costa = models.CharField(
        max_length=20,
        null=True,
        blank=True,
    )
    region_amazonia = models.CharField(
        max_length=20,
        null=True,
        blank=True,
    )
    total_nacional = models.CharField(
        max_length=20,
        null=True,
        blank=True,
    )
    #2023
    observacion_sobre_cedula = models.CharField(max_length=99,null=True,blank=True)

    def get_atributos_incoherentes():
        return []
    
    def get_lista_alias():
        return {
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
    identificador = models.ForeignKey(Identificador, null = False,  on_delete = models.DO_NOTHING)
    anyo = models.IntegerField(verbose_name= "Año" , validators= [MinValueValidator(1),MaxValueValidator(9999)], null=True)
    
    # Información Básica del Cultivo
    numero_de_linea = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(25)],null=True, blank=True)
    clave_de_cultivo_campo = models.CharField(max_length=100, null=True, blank=True)
    numero_de_terreno = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(150)],null=True, blank=True)
    condicion_de_cultivo_campo = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(3)],null=True, blank=True)
    orden_de_asociamiento = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(40)],null=True, blank=True)
    edad_de_la_plantacion_campo = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(99)],null=True, blank=True)
    
    # Distancias (en metros)
    distancia_entre_plantas_1 = models.FloatField(validators=[MinValueValidator(0.01), MaxValueValidator(20.00)],null=True, blank=True)
    distancia_entre_plantas_2 = models.FloatField(validators=[MinValueValidator(0.01), MaxValueValidator(20.00)],null=True, blank=True)
    semillas_de_mas_uso_campo = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(4)],null=True, blank=True)

    # Superficies (en Hectáreas)
    superficie_plantada_hectareas = models.FloatField(validators=[MinValueValidator(0.01), MaxValueValidator(9999999.99)],null=True, blank=True)
    superficie_en_edad_productiva_hectareas = models.FloatField(validators=[MinValueValidator(0.01), MaxValueValidator(9999999.99)],null=True, blank=True)
    superficie_cosechada_hectareas = models.FloatField(validators=[MinValueValidator(0.01), MaxValueValidator(9999999.99)],null=True, blank=True)
    razon_de_perdida_de_superficie_campo = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(6)],null=True, blank=True)
    
    # Cosecha y Afectación
    cantidad_cosechada = models.FloatField(validators=[MinValueValidator(0.01), MaxValueValidator(999999999.99)],null=True, blank=True)
    nombre_de_la_unidad_de_cosecha = models.CharField(max_length=100, null=True, blank=True)
    equivalencia_en_libras_de_la_unidad_cosechada = models.FloatField(validators=[MinValueValidator(0.01), MaxValueValidator(2200.00)],null=True, blank=True)
    estado_primario_de_la_cosecha = models.CharField(max_length=100, null=True, blank=True) # Sin rango específico indicado en Excel
    afectacion_en_la_produccion = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(7)])

    # Ventas
    cantidad_vendida = models.FloatField(validators=[MinValueValidator(0.01), MaxValueValidator(9999999.99)],null=True, blank=True)
    nombre_de_la_unidad_de_venta = models.CharField(max_length=100, null=True, blank=True)
    equivalencia_en_libras_de_la_unidad_vendida = models.FloatField(validators=[MinValueValidator(0.01), MaxValueValidator(2200.00)],null=True, blank=True)
    estado_primario_de_la_venta = models.CharField(max_length=100, null=True, blank=True)
    venta_mercado_nacional = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(100)],null=True, blank=True)
    venta_mercado_internacional = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(100)],null=True, blank=True)
    venta_destino_centro_de_acopio = models.BooleanField(verbose_name='Venta destino centro de acopio', null=True, blank=True)

    # Destino de la Producción
    autoconsumo = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(9999999.99)],null=True, blank=True)
    almacenamiento = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(9999999.99)],null=True, blank=True)
    desperdicio = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(9999999.99)],null=True, blank=True)
    alimento_para_animales = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(9999999.99)],null=True, blank=True)
    semilla = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(9999999.99)],null=True, blank=True)
    otro_destino = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(9999999.99)],null=True, blank=True)

    # Riego y Drenaje
    sistema_de_drenaje = models.BooleanField(verbose_name='Sistema de drenaje', null=True, blank=True)
    porcentaje_que_cubre_el_sistema_de_drenaje = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(100)],null=True, blank=True)
    uso_de_riego = models.BooleanField(verbose_name='Uso de riego', null=True, blank=True)
    superficie_regada_hectareas = models.FloatField(validators=[MinValueValidator(0.01), MaxValueValidator(9999999.99)],null=True, blank=True)
    riego_surcos = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(100)],null=True, blank=True)
    riego_aspersion = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(100)],null=True, blank=True)
    riego_microaspersion = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(100)],null=True, blank=True)
    riego_goteo = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(100)],null=True, blank=True)
    riego_nebulizacion = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(100)],null=True, blank=True)
    riego_otro = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(100)],null=True, blank=True)

    # Uso de Fertilizantes
    uso_de_fertilizantes = models.BooleanField(verbose_name='Uso de fertilizantes', null=True, blank=True)
    
    # Orgánicos
    uso_de_fertilizantes_organicos = models.BooleanField(verbose_name='Uso de fertilizantes organicos', null=True, blank=True)
    cantidad_de_fertilizante_organico_estiercoles = models.FloatField(validators=[MinValueValidator(0.01), MaxValueValidator(999999.99)],null=True, blank=True)
    unidad_de_medida_estiercoles = models.CharField(max_length=100, null=True, blank=True)
    cantidad_de_fertilizante_organico_fermentados = models.FloatField(validators=[MinValueValidator(0.01), MaxValueValidator(999999.99)],null=True, blank=True)
    unidad_de_medida_fermentados = models.CharField(max_length=100, null=True, blank=True)
    cantidad_de_fertilizante_organico_liquidos = models.FloatField(validators=[MinValueValidator(0.01), MaxValueValidator(999999.99)],null=True, blank=True)
    unidad_de_medida_liquidos = models.CharField(max_length=100, null=True, blank=True)
    
    # Químicos
    uso_de_fertilizantes_quimicos = models.BooleanField(verbose_name='Uso de fertilizantes quimicos', null=True, blank=True)
    cantidad_de_fertilizante_quimicos_npk = models.FloatField(validators=[MinValueValidator(0.01), MaxValueValidator(999999.99)],null=True, blank=True)
    unidad_de_medida_quimicos_npk = models.CharField(max_length=100, null=True, blank=True)
    cantidad_de_fertilizante_quimicos_nitrogenado = models.FloatField(validators=[MinValueValidator(0.01), MaxValueValidator(999999.99)],null=True, blank=True)
    unidad_de_medida_quimicos_nitrogenado = models.CharField(max_length=100, null=True, blank=True)
    cantidad_de_fertilizante_quimicos_fosfatado = models.FloatField(validators=[MinValueValidator(0.01), MaxValueValidator(999999.99)],null=True, blank=True)
    unidad_de_medida_quimicos_fosfatado = models.CharField(max_length=100, null=True, blank=True)
    cantidad_de_fertilizante_quimicos_potasico = models.FloatField(validators=[MinValueValidator(0.01), MaxValueValidator(999999.99)],null=True, blank=True)
    unidas_de_medida_quimicos_potasico = models.CharField(max_length=100, null=True, blank=True)

    # Uso de Plaguicidas
    uso_de_plaguicidas = models.BooleanField(verbose_name='Uso de plaguicidas', null=True, blank=True)
    uso_de_plaguicidas_organicos = models.BooleanField(verbose_name='Uso de plaguicidas organicos', null=True, blank=True)
    cantidad_de_plaguicida_organico = models.FloatField(validators=[MinValueValidator(0.01), MaxValueValidator(999999.99)],null=True, blank=True)
    unidas_de_medida_plaguicida_organico = models.CharField(max_length=100, null=True, blank=True)
    
    # Plaguicidas Químicos
    uso_de_plaguicidas_quimicos = models.BooleanField(verbose_name='Uso de plaguicidas quimicos', null=True, blank=True)
    cantidad_de_plaguicida_quimicos_herbicida = models.FloatField(validators=[MinValueValidator(0.01), MaxValueValidator(999999.99)],null=True, blank=True)
    unidad_de_medida_quimicos_herbicida = models.CharField(max_length=100, null=True, blank=True)
    color_de_la_etiqueta_herbicida = models.CharField(max_length=100, null=True, blank=True)
    
    cantidad_de_plaguicida_quimicos_insecticida = models.FloatField(validators=[MinValueValidator(0.01), MaxValueValidator(999999.99)],null=True, blank=True)
    unidad_de_medida_quimicos_insecticida = models.CharField(max_length=100, null=True, blank=True)
    color_etiqueta_insecticida = models.CharField(max_length=100, null=True, blank=True)
    
    cantidad_de_plaguicida_quimicos_fungicida = models.FloatField(validators=[MinValueValidator(0.01), MaxValueValidator(999999.99)],null=True, blank=True)
    unidad_de_medida_quimicos_fungicida = models.CharField(max_length=100, null=True, blank=True)
    color_de_la_etiqueta_fungicida = models.CharField(max_length=100, null=True, blank=True)
    
    cantidad_de_plaguicida_quimicos_otros = models.FloatField(validators=[MinValueValidator(0.01), MaxValueValidator(999999.99)],null=True, blank=True)
    unidad_de_medida_quimicos_otros = models.CharField(max_length=100, null=True, blank=True)
    color_de_la_etiqueta_otros = models.CharField(max_length=100, null=True, blank=True)

    # Trabajadores
    trabajadores_ocasionales_contratados = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(99999)],null=True, blank=True)
    trabajadores_familiares = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(99999)],null=True, blank=True)

    # Datos Generales (Publicación)
    clave_de_cultivo_publicacion = models.CharField(max_length=100, null=True, blank=True)
    sierra = models.CharField(max_length=20, null=True, blank=True)
    costa = models.CharField(max_length=20, null=True, blank=True)
    amazonia = models.CharField(max_length=20, null=True, blank=True)
    zona_no_delimitada = models.CharField(max_length=20, null=True, blank=True)
    total_nacional = models.FloatField(null=True, blank=True)
    produccion_toneladas_metricas = models.FloatField(null=True, blank=True)
    ventas_toneladas_metricas = models.FloatField(null=True, blank=True)

    # Detalle de Pérdidas de Superficie
    superficie_total_perdida = models.FloatField(validators=[MinValueValidator(0.01), MaxValueValidator(9999999.99)],null=True, blank=True)
    perdida_de_superficie_sequia = models.FloatField(validators=[MinValueValidator(0.01), MaxValueValidator(9999999.99)],null=True, blank=True)
    perdida_de_superficie_helada = models.FloatField(validators=[MinValueValidator(0.01), MaxValueValidator(9999999.99)],null=True, blank=True)
    perdida_de_superficie_plagas = models.FloatField(validators=[MinValueValidator(0.01), MaxValueValidator(9999999.99)],null=True, blank=True)
    perdida_de_superficie_enfermedades = models.FloatField(validators=[MinValueValidator(0.01), MaxValueValidator(9999999.99)],null=True, blank=True)
    perdida_de_superficie_inundacion = models.FloatField(validators=[MinValueValidator(0.01), MaxValueValidator(9999999.99)],null=True, blank=True)
    perdida_de_superficie_otra = models.FloatField(validators=[MinValueValidator(0.01), MaxValueValidator(9999999.99)],null=True, blank=True)

    # Detalle por Edad
    edad_de_la_superficie = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(99)],null=True, blank=True)
    superficie_con_edad_menor_a_10_anos = models.FloatField(validators=[MinValueValidator(0.01), MaxValueValidator(9999999.99)],null=True, blank=True)
    superficie_con_edad_de_10_a_20_anos = models.FloatField(validators=[MinValueValidator(0.01), MaxValueValidator(9999999.99)],null=True, blank=True)
    superficie_con_edad_mayor_a_20_anos = models.FloatField(validators=[MinValueValidator(0.01), MaxValueValidator(9999999.99)],null=True, blank=True)

    # Tipo de Semillas
    superficie_semilla_comun = models.FloatField(validators=[MinValueValidator(0.01), MaxValueValidator(9999999.99)],null=True, blank=True)
    superficie_semilla_mejorada = models.FloatField(validators=[MinValueValidator(0.01), MaxValueValidator(9999999.99)],null=True, blank=True)
    superficie_semilla_hibrida_nacional = models.FloatField(validators=[MinValueValidator(0.01), MaxValueValidator(9999999.99)],null=True, blank=True)
    superficie_semilla_hibrida_internacional = models.FloatField(validators=[MinValueValidator(0.01), MaxValueValidator(9999999.99)],null=True, blank=True)

    # Detalles de Tratamiento
    superficie_con_riego = models.FloatField(validators=[MinValueValidator(0.01), MaxValueValidator(9999999.99)],null=True, blank=True)
    superficie_con_fertilizantes = models.FloatField(validators=[MinValueValidator(0.01), MaxValueValidator(9999999.99)],null=True, blank=True)
    superficie_con_fitosanitarios = models.FloatField(validators=[MinValueValidator(0.01), MaxValueValidator(9999999.99)],null=True, blank=True)
    condicion_de_cultivo_publicacion = models.CharField(max_length=100, verbose_name='Condicion de cultivo (publicacion)', null=True, blank=True)

    # Variables Estadísticas
    factor_de_expansion = models.FloatField(null=True, blank=True)

    # 2016-2017: nueva clave técnica asignada al cultivo.
    nueva_clave_de_cultivo = models.PositiveIntegerField(
        null=True,
        blank=True,
    )

    # 2016-2022: factores utilizados para convertir la producción.
    factor_de_conversion_fresco = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        null=True,
        blank=True,
    )
    factor_de_conversion_seco = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        null=True,
        blank=True,
    )

    # 2017-2018: labores realizadas sobre el cultivo.
    # Los CSV utilizan los códigos 1 y 2, por lo que se conservan como enteros.
    control_de_maleza = models.BooleanField(
        null=True,
        blank=True,
    )
    poda = models.BooleanField(
        null=True,
        blank=True,
    )
    polinizacion = models.BooleanField(
        null=True,
        blank=True,
    )
    proteccion_del_fruto = models.BooleanField(
        null=True,
        blank=True,
    )

    # 2018-2021: protección o asistencia agrícola.
    # Los CSV utilizan los códigos 1 y 2.
    seguro_agricola = models.BooleanField(
        null=True,
        blank=True,
    )
    kit_agricola_mag = models.BooleanField(
        null=True,
        blank=True,
    )

    # 2019: valor asociado al seguro agrícola.
    valor_del_seguro_agricola = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
    )

    # 2019: compra de semillas.
    cantidad_comprada_de_semilla = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
    )
    unidad_de_medida_semilla_comprada = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
    )
    coste_por_unidad_de_semilla = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
    )

    # 2019 y 2024: precio medio de la unidad vendida.
    precio_promedio_unidad = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
    )

    # 2020: observaciones de otros cultivos permanentes.
    observaciones_otros_cultivos = models.TextField(
        null=True,
        blank=True,
    )

    # 2023: códigos del tipo concreto de abono utilizado.
    tipo_de_abono_organico_solido = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
    )
    tipo_de_abono_organico_liquido = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
    )
    tipo_de_abono_quimico_npk = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
    )
    tipo_de_abono_quimico_nitrogenado = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
    )
    tipo_de_abono_quimico_fosfatado = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
    )
    tipo_de_abono_quimico_potasico = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
    )

    # 2024: desglose de trabajadores contratados por sexo.
    trabajadores_contratados_hombres = models.PositiveIntegerField(
        null=True,
        blank=True,
    )
    trabajadores_contratados_mujeres = models.PositiveIntegerField(
        null=True,
        blank=True,
    )

    def get_atributos_incoherentes():
        return ["total_nacional"]
    
    def get_lista_alias():
        return {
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
    identificador = models.ForeignKey(Identificador, null = False,  on_delete = models.DO_NOTHING)
    anyo = models.IntegerField(verbose_name= "Año" , validators= [MinValueValidator(1),MaxValueValidator(9999)], null=True)

# Datos generales del cultivo
    numero_de_linea = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(25)],
        null=True,
        blank=True,
    )

    # El CSV contiene nombres de cultivos, no códigos numéricos
    clave_de_cultivo_campo = models.CharField(
        max_length=100,
        null=True,
        blank=True,
    )

    numero_de_terreno = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(150)],
        null=True,
        blank=True,
    )

    condicion_de_cultivo_campo = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(3)],
        null=True,
        blank=True,
    )

    orden_de_asociamiento = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(40)],
        null=True,
        blank=True,
    )

    preparacion_de_suelo = models.BooleanField(
        verbose_name="Preparación de suelo",
        null=True,
        blank=True,
    )

    semillas_de_mas_uso_campo = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        null=True,
        blank=True,
    )

    # Fechas de siembra y cosecha
    mes_de_siembra = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(12)],
        null=True,
        blank=True,
    )

    ano_de_siembra = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(99)],
        null=True,
        blank=True,
        verbose_name= "Año de Siembra"
    )

    mes_de_cosecha = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(12)],
        null=True,
        blank=True,
    )

    # Superficies
    superficie_plantada_hectareas = models.FloatField(
        validators=[
            MinValueValidator(0.01),
            MaxValueValidator(9999999.99),
        ],
        null=True,
        blank=True,
    )

    superficie_cosechada_hectareas = models.FloatField(
        validators=[
            MinValueValidator(0.01),
            MaxValueValidator(9999999.99),
        ],
        null=True,
        blank=True,
    )

    razon_de_perdida_de_superficie_campo = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(6)],
        null=True,
        blank=True,
    )

    # Cosecha y afectación
    cantidad_cosechada = models.FloatField(
        validators=[
            MinValueValidator(0.01),
            MaxValueValidator(9999999.99),
        ],
        null=True,
        blank=True,
    )

    nombre_de_la_unidad_de_cosecha = models.CharField(
        max_length=30,
        null=True,
        blank=True,
    )

    equivalencia_en_libras_de_la_unidad_cosechada = models.FloatField(
        validators=[
            MinValueValidator(0.01),
            MaxValueValidator(2200.00),
        ],
        null=True,
        blank=True,
    )

    estado_primario_de_la_cosecha = models.CharField(
        max_length=30,
        null=True,
        blank=True,
    )

    afectacion_en_la_produccion = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(7)],
        null=True,
        blank=True,
    )

    # Ventas
    cantidad_vendida = models.FloatField(
        validators=[
            MinValueValidator(0.01),
            MaxValueValidator(9999999.99),
        ],
        null=True,
        blank=True,
    )

    nombre_de_la_unidad_de_venta = models.CharField(
        max_length=30,
        null=True,
        blank=True,
    )

    equivalencia_en_libras_de_la_unidad_vendida = models.FloatField(
        validators=[
            MinValueValidator(0.01),
            MaxValueValidator(2200.00),
        ],
        null=True,
        blank=True,
    )

    estado_primario_de_la_venta = models.CharField(
        max_length=30,
        null=True,
        blank=True,
    )

    venta_mercado_nacional = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        null=True,
        blank=True,
    )

    venta_mercado_internacional = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        null=True,
        blank=True,
    )

    venta_destino_centro_de_acopio = models.BooleanField(
        verbose_name="Venta destinada a un centro de acopio",
        null=True,
        blank=True,
    )

    # Otros destinos de la producción
    autoconsumo = models.FloatField(
        validators=[
            MinValueValidator(0),
            MaxValueValidator(999999999.99),
        ],
        null=True,
        blank=True,
    )

    almacenamiento = models.FloatField(
        validators=[
            MinValueValidator(0),
            MaxValueValidator(999999999.99),
        ],
        null=True,
        blank=True,
    )

    desperdicio = models.FloatField(
        validators=[
            MinValueValidator(0),
            MaxValueValidator(999999999.99),
        ],
        null=True,
        blank=True,
    )

    alimento_para_animales = models.FloatField(
        validators=[
            MinValueValidator(0),
            MaxValueValidator(999999999.99),
        ],
        null=True,
        blank=True,
    )

    semilla = models.FloatField(
        validators=[
            MinValueValidator(0),
            MaxValueValidator(999999999.99),
        ],
        null=True,
        blank=True,
    )

    otro_destino = models.FloatField(
        validators=[
            MinValueValidator(0),
            MaxValueValidator(999999999.99),
        ],
        null=True,
        blank=True,
    )

    # Riego, drenaje y preparación del suelo
    sistema_de_drenaje = models.BooleanField(
        verbose_name="Sistema de drenaje",
        null=True,
        blank=True,
    )

    porcentaje_que_cubre_el_sistema_de_drenaje = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        null=True,
        blank=True,
    )

    preparacion_del_suelo_utilizada = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(7)],
        null=True,
        blank=True,
    )

    uso_de_riego = models.BooleanField(
        verbose_name="Uso de riego",
        null=True,
        blank=True,
    )

    superficie_regada_hectareas = models.FloatField(
        validators=[
            MinValueValidator(0.01),
            MaxValueValidator(9999999.99),
        ],
        null=True,
        blank=True,
    )

    riego_surcos = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        null=True,
        blank=True,
    )

    riego_aspersion = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        null=True,
        blank=True,
    )

    riego_microaspersion = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        null=True,
        blank=True,
    )

    riego_goteo = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        null=True,
        blank=True,
    )

    riego_nebulizacion = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        null=True,
        blank=True,
    )

    riego_otro = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        null=True,
        blank=True,
    )

    # Fertilizantes
    uso_de_fertilizantes = models.BooleanField(
        verbose_name="Uso de fertilizantes",
        null=True,
        blank=True,
    )

    uso_de_fertilizantes_organicos = models.BooleanField(
        verbose_name="Uso de fertilizantes orgánicos",
        null=True,
        blank=True,
    )

    # Fertilizantes orgánicos
    cantidad_de_fertilizante_organico_estiercoles = models.FloatField(
        validators=[
            MinValueValidator(0.01),
            MaxValueValidator(999999.99),
        ],
        null=True,
        blank=True,
    )

    unidad_de_medida_estiercoles = models.CharField(
        max_length=20,
        null=True,
        blank=True,
    )

    cantidad_de_fertilizante_organico_fermentados = models.FloatField(
        validators=[
            MinValueValidator(0.01),
            MaxValueValidator(999999.99),
        ],
        null=True,
        blank=True,
    )

    unidad_de_medida_fermentados = models.CharField(
        max_length=20,
        null=True,
        blank=True,
    )

    cantidad_de_fertilizante_organico_liquidos = models.FloatField(
        validators=[
            MinValueValidator(0.01),
            MaxValueValidator(999999.99),
        ],
        null=True,
        blank=True,
    )

    unidad_de_medida_liquidos = models.CharField(
        max_length=20,
        null=True,
        blank=True,
    )

    # Fertilizantes químicos
    uso_de_fertilizantes_quimicos = models.BooleanField(
        verbose_name="Uso de fertilizantes químicos",
        null=True,
        blank=True,
    )

    cantidad_de_fertilizante_quimicos_npk = models.FloatField(
        validators=[
            MinValueValidator(0.01),
            MaxValueValidator(999999.99),
        ],
        null=True,
        blank=True,
    )

    unidad_de_medida_quimicos_npk = models.CharField(
        max_length=20,
        null=True,
        blank=True,
    )

    cantidad_de_fertilizante_quimicos_nitrogenado = models.FloatField(
        validators=[
            MinValueValidator(0.01),
            MaxValueValidator(999999.99),
        ],
        null=True,
        blank=True,
    )

    unidad_de_medida_quimicos_nitrogenado = models.CharField(
        max_length=20,
        null=True,
        blank=True,
    )

    cantidad_de_fertilizante_quimicos_fosfatado = models.FloatField(
        validators=[
            MinValueValidator(0.01),
            MaxValueValidator(999999.99),
        ],
        null=True,
        blank=True,
    )

    unidad_de_medida_quimicos_fosfatado = models.CharField(
        max_length=20,
        null=True,
        blank=True,
    )

    cantidad_de_fertilizante_quimicos_potasico = models.FloatField(
        validators=[
            MinValueValidator(0.01),
            MaxValueValidator(999999.99),
        ],
        null=True,
        blank=True,
    )

    unidad_de_medida_quimicos_potasico = models.CharField(
        max_length=20,
        null=True,
        blank=True,
    )

    # Plaguicidas
    uso_de_plaguicidas = models.BooleanField(
        verbose_name="Uso de plaguicidas",
        null=True,
        blank=True,
    )

    uso_de_plaguicidas_organicos = models.BooleanField(
        verbose_name="Uso de plaguicidas orgánicos",
        null=True,
        blank=True,
    )

    cantidad_de_plaguicida_organico = models.FloatField(
        validators=[
            MinValueValidator(0.01),
            MaxValueValidator(999999.99),
        ],
        null=True,
        blank=True,
    )

    unidad_de_medida_plaguicida_organico = models.CharField(
        max_length=20,
        null=True,
        blank=True,
    )

    # Plaguicidas químicos
    uso_de_plaguicidas_quimicos = models.BooleanField(
        verbose_name="Uso de plaguicidas químicos",
        null=True,
        blank=True,
    )

    cantidad_de_plaguicida_quimicos_herbicida = models.FloatField(
        validators=[
            MinValueValidator(0.01),
            MaxValueValidator(999999.99),
        ],
        null=True,
        blank=True,
    )

    unidad_de_medida_quimicos_herbicida = models.CharField(
        max_length=20,
        null=True,
        blank=True,
    )

    color_de_la_etiqueta_herbicida = models.CharField(
        max_length=15,
        null=True,
        blank=True,
    )

    cantidad_de_plaguicida_quimicos_insecticida = models.FloatField(
        validators=[
            MinValueValidator(0.01),
            MaxValueValidator(999999.99),
        ],
        null=True,
        blank=True,
    )

    unidad_de_medida_quimicos_insecticida = models.CharField(
        max_length=20,
        null=True,
        blank=True,
    )

    color_etiqueta_insecticida = models.CharField(
        max_length=15,
        null=True,
        blank=True,
    )

    cantidad_de_plaguicida_quimicos_fungicida = models.FloatField(
        validators=[
            MinValueValidator(0.01),
            MaxValueValidator(999999.99),
        ],
        null=True,
        blank=True,
    )

    unidad_de_medida_quimicos_fungicida = models.CharField(
        max_length=20,
        null=True,
        blank=True,
    )

    color_de_la_etiqueta_fungicida = models.CharField(
        max_length=15,
        null=True,
        blank=True,
    )

    cantidad_de_plaguicida_quimicos_otros = models.FloatField(
        validators=[
            MinValueValidator(0.01),
            MaxValueValidator(999999.99),
        ],
        null=True,
        blank=True,
    )

    unidad_de_medida_quimicos_otros = models.CharField(
        max_length=20,
        null=True,
        blank=True,
    )

    color_de_la_etiqueta_otros = models.CharField(
        max_length=15,
        null=True,
        blank=True,
    )

    # Trabajadores
    trabajadores_ocasionales_contratados = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(9999)],
        null=True,
        blank=True,
    )

    trabajadores_familiares = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(9999)],
        null=True,
        blank=True,
    )

    # Intención de siembra
    piensa_sembrar_el_proximo_cuatrimestre = models.BooleanField(
        verbose_name="Piensa sembrar el próximo cuatrimestre",
        null=True,
        blank=True,
    )

    superficie_intencion_siembra = models.FloatField(
        validators=[
            MinValueValidator(0.01),
            MaxValueValidator(9999999.99),
        ],
        null=True,
        blank=True,
    )

    superficie_intencion_siembra_hectareas = models.FloatField(
        validators=[
            MinValueValidator(0.01),
            MaxValueValidator(9999999.99),
        ],
        null=True,
        blank=True,
    )

    mes_intencion_siembra = models.CharField(
        max_length=15,
        null=True,
        blank=True,
    )

    condicion_cultivo_interna = models.BooleanField(
        verbose_name="Condición de cultivo interna",
        null=True,
        blank=True,
    )

    cultivo_intencion_siembra_1 = models.CharField(
        max_length=100,
        null=True,
        blank=True,
    )

    cultivo_intencion_siembra_2 = models.CharField(
        max_length=100,
        null=True,
        blank=True,
    )

    # Datos generales de publicación
    produccion_toneladas_metricas = models.FloatField(
        null=True,
        blank=True,
    )

    clave_de_cultivo_publicacion = models.CharField(
        max_length=100,
        null=True,
        blank=True,
    )

    # Clasificación por región
    sierra = models.CharField(
        max_length=20,
        null=True,
        blank=True,
    )

    costa = models.CharField(
        max_length=20,
        null=True,
        blank=True,
    )

    amazonia = models.CharField(
        max_length=20,
        null=True,
        blank=True,
    )

    zona_no_delimitada = models.CharField(
        max_length=20,
        null=True,
        blank=True,
    )

    total_nacional = models.FloatField(
        null=True,
        blank=True,
    )

    # Detalle de pérdidas de superficie
    superficie_total_perdida = models.FloatField(
        validators=[
            MinValueValidator(0.01),
            MaxValueValidator(9999999.99),
        ],
        null=True,
        blank=True,
    )

    perdida_de_superficie_sequia = models.FloatField(
        validators=[
            MinValueValidator(0.01),
            MaxValueValidator(9999999.99),
        ],
        null=True,
        blank=True,
    )

    perdida_de_superficie_helada = models.FloatField(
        validators=[
            MinValueValidator(0.01),
            MaxValueValidator(9999999.99),
        ],
        null=True,
        blank=True,
    )

    perdida_de_superficie_plagas = models.FloatField(
        validators=[
            MinValueValidator(0.01),
            MaxValueValidator(9999999.99),
        ],
        null=True,
        blank=True,
    )

    perdida_de_superficie_enfermedades = models.FloatField(
        validators=[
            MinValueValidator(0.01),
            MaxValueValidator(9999999.99),
        ],
        null=True,
        blank=True,
    )

    perdida_de_superficie_inundacion = models.FloatField(
        validators=[
            MinValueValidator(0.01),
            MaxValueValidator(9999999.99),
        ],
        null=True,
        blank=True,
    )

    perdida_de_superficie_otra = models.FloatField(
        validators=[
            MinValueValidator(0.01),
            MaxValueValidator(9999999.99),
        ],
        null=True,
        blank=True,
    )

    # Tipo de semillas
    superficie_semilla_comun = models.FloatField(
        validators=[
            MinValueValidator(0.01),
            MaxValueValidator(9999999.99),
        ],
        null=True,
        blank=True,
    )

    superficie_semilla_mejorada = models.FloatField(
        validators=[
            MinValueValidator(0.01),
            MaxValueValidator(9999999.99),
        ],
        null=True,
        blank=True,
    )

    superficie_semilla_certificada = models.FloatField(
        validators=[
            MinValueValidator(0.01),
            MaxValueValidator(9999999.99),
        ],
        null=True,
        blank=True,
    )

    superficie_semilla_hibrida_nacional = models.FloatField(
        validators=[
            MinValueValidator(0.01),
            MaxValueValidator(9999999.99),
        ],
        null=True,
        blank=True,
    )

    superficie_semilla_hibrida_internacional = models.FloatField(
        validators=[
            MinValueValidator(0.01),
            MaxValueValidator(9999999.99),
        ],
        null=True,
        blank=True,
    )

    # Superficies tratadas
    superficie_con_riego = models.FloatField(
        validators=[
            MinValueValidator(0.01),
            MaxValueValidator(9999999.99),
        ],
        null=True,
        blank=True,
    )

    superficie_con_fertilizantes = models.FloatField(
        validators=[
            MinValueValidator(0.01),
            MaxValueValidator(9999999.99),
        ],
        null=True,
        blank=True,
    )

    superficie_con_fitosanitarios = models.FloatField(
        validators=[
            MinValueValidator(0.01),
            MaxValueValidator(9999999.99),
        ],
        null=True,
        blank=True,
    )

    ventas_toneladas_metricas = models.FloatField(
        null=True,
        blank=True,
    )

    condicion_de_cultivo_publicacion = models.CharField(
        max_length=15,
        null=True,
        blank=True,
    )

    # Variables estadísticas
    factor_de_expansion = models.FloatField(
        null=True,
        blank=True,
    )

    def get_atributos_incoherentes():
        return ["total_nacional"]
    
    def get_lista_alias():
        return {
            "numero_de_linea": ["ct_numl"],
            "clave_de_cultivo_campo": ["rc_clacul"],
            "numero_de_terreno": ["ct_numt"],
            "condicion_de_cultivo_campo": ["ct_k504"],
            "orden_de_asociamiento": ["ct_k505"],
            "preparacion_de_suelo": ["ct_prepa_suelo"],
            "semillas_de_mas_uso_campo": ["ct_k506"],

            "mes_de_siembra": ["ct_k507"],
            "ano_de_siembra": ["ct_k508"],
            "mes_de_cosecha": ["ct_k509"],

            "superficie_plantada_hectareas": ["ct_k510ha"],
            "superficie_cosechada_hectareas": ["ct_k511ha"],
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

            "autoconsumo": ["ct_rdproven1"],
            "almacenamiento": ["ct_rdproven2"],
            "desperdicio": ["ct_rdproven3"],
            "alimento_para_animales": ["ct_rdproven4"],
            "semilla": ["ct_rdproven5"],
            "otro_destino": ["ct_rdproven6"],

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

            "uso_de_fertilizantes": ["ct_aferti"],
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

            "uso_de_plaguicidas": ["ct_apliplagui"],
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
            ],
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
            "zona_no_delimitada": ["ct_znd"],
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
    identificador = models.ForeignKey(Identificador, null = False,  on_delete = models.DO_NOTHING)
    anyo = models.IntegerField(verbose_name= "Año" , validators= [MinValueValidator(1),MaxValueValidator(9999)], null=True)
    # Superficie
    superficie_hectareas = models.FloatField(
        validators=[MinValueValidator(0.01), MaxValueValidator(9999999.99)],
        verbose_name='Superficie en hectáreas'
    )

    # Trabajadores - Totales Generales
    total_trabajadores = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5000)],
        verbose_name='Trabajadores Total'
    )
    total_hombres = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5000)],
        verbose_name='Total Hombres'
    )
    total_mujeres = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5000)],
        verbose_name='Total Mujeres'
    )

    # Categoría 1 de Trabajadores (Ej: Familiares / Socios / Sin remuneración)
    subtotal_categoria_1 = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(20)],
        verbose_name='Subtotal Categoría de Persona productora y Familiares'
    )
    hombres_categoria_1 = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(20)],
        verbose_name='Hombres Categoría de Persona productora y Familiares'
    )
    mujeres_categoria_1 = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(20)],
        verbose_name='Mujeres Categoría de Persona productora y Familiares'
    )

    # Categoría 2 de Trabajadores (Ej: Permanentes Remunerados)
    subtotal_categoria_2 = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5000)],
        verbose_name='Subtotal Categoría Remunerados Permanentes'
    )
    hombres_categoria_2 = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5000)],
        verbose_name='Hombres Categoría Remunerados Permanentes'
    )
    mujeres_categoria_2 = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5000)],
        verbose_name='Mujeres Categoría Remunerados Permanentes'
    )

    # Categoría 3 de Trabajadores (Ej: Ocasionales / Temporales)
    subtotal_categoria_3 = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5000)],
        verbose_name='Subtotal Categoría Remunerados Ocasionales'
    )
    hombres_categoria_3 = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5000)],
        verbose_name='Hombres Categoría Remunerados Ocasionales'
    )
    mujeres_categoria_3 = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5000)],
        verbose_name='Mujeres Categoría Remunerados Ocasionales'
    )

    # Variables de Región
    sierra = models.CharField(max_length=20, null=True, blank=True)
    costa = models.CharField(max_length=20, null=True, blank=True)
    amazonia = models.CharField(max_length=20, null=True, blank=True)
    zona_no_delimitada = models.CharField(max_length=20, null=True, blank=True)
    
    # Totales y Estadísticas
    total_nacional = models.FloatField(null=True, blank=True, verbose_name='Total Nacional')
    factor_expansion = models.FloatField(null=True, blank=True, verbose_name='Factor de expansión')

    def get_atributos_incoherentes():
        return ["total_nacional"]
    
    def get_lista_alias():
        return {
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
            ],

            "total_nacional": [
                "eu_tn"
            ],
            "factor_expansion": [
                "fact_exp_fin"
            ],
        }

class FlorPermanente(models.Model):
    identificador = models.ForeignKey(Identificador, null = False,  on_delete = models.DO_NOTHING)
    anyo = models.IntegerField(verbose_name= "Año" , validators= [MinValueValidator(1),MaxValueValidator(9999)], null=True)
    # Información Básica de la Flor / Cultivo
    numero_de_linea = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(9)])
    clave_de_cultivo_campo = models.CharField(max_length=30, null=True, blank=True)
    numero_de_terreno = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(150)])
    condicion_de_cultivo_campo = models.CharField(max_length= 30 ,verbose_name='Condición de cultivo campo', null=True, blank=True)
    edad_de_la_plantacion = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(99)])
    
    # Superficies (en Hectáreas)
    superficie_sembrada_hectareas = models.FloatField(validators=[MinValueValidator(0.01), MaxValueValidator(9999999.99)])
    superficie_cosechada_hectareas = models.FloatField(validators=[MinValueValidator(0.01), MaxValueValidator(9999999.99)])

    # Datos de Producción / Plantas
    numero_total_de_plantas = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(100000000)])
    numero_de_tallos_cortados = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(100000000000)])
    unidad_de_embalaje = models.CharField(max_length=30, null=True, blank=True)
    numero_total_de_unidades_de_embalaje_vendidas = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(9999999999)])
    tallos_por_unidad_de_embalaje = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(700)])

    # Ventas de Mercado
    ventas_mercado_nacional = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(100)])
    ventas_mercado_internacional = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(100)])

    # Prácticas Culturales (Booleanos convertidos del rango 1-2)
    preparacion_suelo = models.BooleanField(verbose_name='Preparación suelo ', null=True, blank=True)
    poda = models.BooleanField(verbose_name='Poda', null=True, blank=True)
    tutoreo = models.BooleanField(verbose_name='Tutoreo', null=True, blank=True)
    despunte = models.BooleanField(verbose_name='Despunte', null=True, blank=True)
    
    # Riego
    uso_de_riego = models.BooleanField(verbose_name='Uso de riego', null=True, blank=True)
    superficie_regada_hectareas = models.FloatField(validators=[MinValueValidator(0.01), MaxValueValidator(999999.99)])
    riego_surcos = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(100)])
    riego_aspersion = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(100)])
    riego_microaspersion = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(100)])
    riego_goteo = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(100)])
    riego_nebulizacion = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(100)])
    riego_otro = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(100)])

    # Fertilizantes
    uso_de_fertilizantes = models.BooleanField(verbose_name='Uso de fertilizantes', null=True, blank=True)
    uso_de_fertilizantes_organicos = models.BooleanField(verbose_name='Uso de fertilizantes orgánicos', null=True, blank=True)
    
    cantidad_de_fertilizante_organico_estiercoles = models.FloatField(validators=[MinValueValidator(0.01), MaxValueValidator(999999.99)])
    unidad_de_medida_estiercoles = models.CharField(max_length=30, null=True, blank=True)
    cantidad_de_fertilizante_organico_fermentados = models.FloatField(validators=[MinValueValidator(0.01), MaxValueValidator(999999.99)])
    unidad_de_medida_fermentados = models.CharField(max_length=30, null=True, blank=True)
    cantidad_de_fertilizante_organico_liquidos = models.FloatField(validators=[MinValueValidator(0.01), MaxValueValidator(999999.99)])
    unidad_de_medida_liquidos = models.CharField(max_length=30, null=True, blank=True)
    
    uso_de_fertilizantes_quimicos = models.BooleanField(verbose_name='Uso de fertilizantes químicos', null=True, blank=True)
    
    cantidad_de_fertilizante_quimicos_npk = models.FloatField(validators=[MinValueValidator(0.01), MaxValueValidator(999999.99)])
    unidad_de_medida_quimicos_npk = models.CharField(max_length=30, null=True, blank=True)
    cantidad_de_fertilizante_quimicos_nitrogenado = models.FloatField(validators=[MinValueValidator(0.01), MaxValueValidator(999999.99)])
    unidad_de_medida_quimicos_nitrogenado = models.CharField(max_length=30, null=True, blank=True)
    cantidad_de_fertilizante_quimicos_fosfatado = models.FloatField(validators=[MinValueValidator(0.01), MaxValueValidator(999999.99)])
    unidad_de_medida_quimicos_fosfatado = models.CharField(max_length=30, null=True, blank=True)
    cantidad_de_fertilizante_quimicos_potasico = models.FloatField(validators=[MinValueValidator(0.01), MaxValueValidator(999999.99)])
    unidas_de_medida_quimicos_potasico = models.CharField(max_length=30, null=True, blank=True)

    # Plaguicidas
    uso_de_plaguicidas = models.BooleanField(verbose_name='Uso de plaguicidas', null=True, blank=True)
    uso_de_plaguicidas_organicos = models.BooleanField(verbose_name='Uso de plaguicidas orgánicos', null=True, blank=True)
    
    cantidad_de_plaguicida_organico = models.FloatField(validators=[MinValueValidator(0.01), MaxValueValidator(999999.99)])
    unidas_de_medida_plaguicida_organico = models.CharField(max_length=30, null=True, blank=True)
    
    uso_de_plaguicidas_quimicos = models.BooleanField(verbose_name='Uso de plaguicidas químicos', null=True, blank=True)
    
    cantidad_de_plaguicida_quimicos_herbicida = models.FloatField(validators=[MinValueValidator(0.01), MaxValueValidator(999999.99)])
    unidad_de_medida_quimicos_herbicida = models.CharField(max_length=30, null=True, blank=True)
    color_de_la_etiqueta_herbicida = models.CharField(max_length=30, null=True, blank=True)
    
    cantidad_de_plaguicida_quimicos_insecticida = models.FloatField(validators=[MinValueValidator(0.01), MaxValueValidator(999999.99)])
    unidad_de_medida_quimicos_insecticida = models.CharField(max_length=30, null=True, blank=True)
    color_de_la_etiqueta_insecticida = models.CharField(max_length=30, null=True, blank=True)
    
    cantidad_de_plaguicida_quimicos_fungicida = models.FloatField(validators=[MinValueValidator(0.01), MaxValueValidator(999999.99)])
    unidad_de_medida_quimicos_fungicida = models.CharField(max_length=30, null=True, blank=True)
    color_de_la_etiqueta_fungicida = models.CharField(max_length=30, null=True, blank=True)
    
    cantidad_de_plaguicida_quimicos_otros = models.FloatField(validators=[MinValueValidator(0.01), MaxValueValidator(999999.99)])
    unidad_de_medida_quimicos_otros = models.CharField(max_length=30, null=True, blank=True)
    color_de_la_etiqueta_otros = models.CharField(max_length=30, null=True, blank=True)

    # Trabajadores
    trabajadores_ocasionales_contratados = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(9999)])
    trabajadores_familiares = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(9999)])

    # Datos Generales (Publicación)
    clave_de_cultivo_publicacion = models.CharField(max_length=30, null=True, blank=True)
    
    # Detalle de Ventas (Variables derivadas, sin rango establecido)
    ventas_full_tabaco = models.FloatField(null=True, blank=True)
    ventas_tabaco = models.FloatField(null=True, blank=True)
    ventas_bonche = models.FloatField(null=True, blank=True)
    ventas_bouquet = models.FloatField(null=True, blank=True)
    
    # Variables Estadísticas
    total_nacional = models.FloatField(null=True, blank=True)
    factor_de_expansion = models.FloatField(null=True, blank=True)

    def get_atributos_incoherentes():
        return ["total_nacional"]
    def get_lista_alias():
        return {
            "numero_de_linea": ["fp_numl"],
            "clave_de_cultivo_campo": ["rc_clacul"],
            "numero_de_terreno": ["fp_numt"],
            "condicion_de_cultivo_campo": ["fp_k704"],
            "edad_de_la_plantacion": ["fp_k705"],
            "superficie_sembrada_hectareas": ["fp_k706ha"],
            "superficie_cosechada_hectareas": ["fp_k707ha"],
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
            "uso_de_fertilizantes": ["fp_aferti"],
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
            "uso_de_plaguicidas": ["fp_apliplagui"],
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
            "trabajadores_ocasionales_contratados": ["fp_totrabcont"],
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
    identificador = models.ForeignKey(Identificador, null = False,  on_delete = models.DO_NOTHING)
    anyo = models.IntegerField(verbose_name= "Año" , validators= [MinValueValidator(1),MaxValueValidator(9999)], null=True)
    # Datos generales del cultivo / flor
    numero_de_linea = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(99)],
        null=True,
        blank=True
    )

    # El CSV contiene nombres como "ANÉMONA" o "RANÚNCULOS"
    clave_de_cultivo_campo = models.CharField(
        max_length=100,
        null=True,
        blank=True
    )

    numero_de_terreno = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(150)],
        null=True,
        blank=True
    )

    # Contiene "BAJO INVERNADERO" y "CAMPO ABIERTO"
    condicion_de_cultivo_campo = models.CharField(
        max_length=30,
        null=True,
        blank=True
    )

    # Fechas
    fecha_de_siembra_mes = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(12)],
        null=True,
        blank=True,
        verbose_name="Mes de siembra"
    )

    fecha_de_siembra_ano = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(99)],
        null=True,
        blank=True,
        verbose_name="Año de siembra"
    )

    mes_de_cosecha = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(12)],
        null=True,
        blank=True
    )

    # Superficies
    superficie_sembrada_hectareas = models.FloatField(
        validators=[
            MinValueValidator(0.01),
            MaxValueValidator(999999.99)
        ],
        null=True,
        blank=True
    )

    superficie_cosechada_hectareas = models.FloatField(
        validators=[
            MinValueValidator(0.01),
            MaxValueValidator(999999.99)
        ],
        null=True,
        blank=True
    )

    # Producción y plantas
    numero_total_de_plantas = models.IntegerField(
        validators=[
            MinValueValidator(1),
            MaxValueValidator(10000000)
        ],
        null=True,
        blank=True
    )

    numero_de_tallos_cortados = models.IntegerField(
        validators=[
            MinValueValidator(1),
            MaxValueValidator(100000000)
        ],
        null=True,
        blank=True
    )

    # Contiene FULL TABACO, TABACO, BONCHE y BOUQUET
    unidad_de_embalaje = models.CharField(
        max_length=20,
        null=True,
        blank=True
    )

    numero_total_de_unidades_de_embalaje_vendidas = models.FloatField(
        validators=[
            MinValueValidator(1),
            MaxValueValidator(9999999.99)
        ],
        null=True,
        blank=True
    )

    tallos_por_unidad_de_embalaje = models.IntegerField(
        validators=[
            MinValueValidator(1),
            MaxValueValidator(700)
        ],
        null=True,
        blank=True
    )

    # Ventas
    ventas_mercado_nacional = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        null=True,
        blank=True
    )

    ventas_mercado_internacional = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        null=True,
        blank=True
    )

    # Prácticas culturales
    preparacion_del_suelo = models.BooleanField(null=True, blank=True)
    poda = models.BooleanField(null=True, blank=True)
    tutoreo = models.BooleanField(null=True, blank=True)
    despunte = models.BooleanField(null=True, blank=True)

    # Riego
    uso_de_riego = models.BooleanField(null=True, blank=True)

    superficie_regada_hectareas = models.FloatField(
        validators=[
            MinValueValidator(0.01),
            MaxValueValidator(999999.99)
        ],
        null=True,
        blank=True
    )

    riego_surcos = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        null=True,
        blank=True
    )

    riego_aspersion = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        null=True,
        blank=True
    )

    riego_microaspersion = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        null=True,
        blank=True
    )

    riego_goteo = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        null=True,
        blank=True
    )

    riego_nebulizacion = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        null=True,
        blank=True
    )

    riego_otro = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        null=True,
        blank=True
    )

    # Fertilizantes
    uso_de_fertilizantes = models.BooleanField(null=True, blank=True)

    uso_de_fertilizantes_organicos = models.BooleanField(
        null=True,
        blank=True
    )

    cantidad_de_fertilizante_organico_estiercoles = models.FloatField(
        validators=[
            MinValueValidator(0.01),
            MaxValueValidator(999999.99)
        ],
        null=True,
        blank=True
    )

    unidad_de_medida_estiercoles = models.CharField(
        max_length=20,
        null=True,
        blank=True
    )

    cantidad_de_fertilizante_organico_fermentados = models.FloatField(
        validators=[
            MinValueValidator(0.01),
            MaxValueValidator(999999.99)
        ],
        null=True,
        blank=True
    )

    unidad_de_medida_fermentados = models.CharField(
        max_length=20,
        null=True,
        blank=True
    )

    cantidad_de_fertilizante_organico_liquidos = models.FloatField(
        validators=[
            MinValueValidator(0.01),
            MaxValueValidator(999999.99)
        ],
        null=True,
        blank=True
    )

    unidad_de_medida_liquidos = models.CharField(
        max_length=20,
        null=True,
        blank=True
    )

    uso_de_fertilizantes_quimicos = models.BooleanField(
        null=True,
        blank=True
    )

    cantidad_de_fertilizante_quimicos_npk = models.FloatField(
        validators=[
            MinValueValidator(0.01),
            MaxValueValidator(999999.99)
        ],
        null=True,
        blank=True
    )

    unidad_de_medida_quimicos_npk = models.CharField(
        max_length=20,
        null=True,
        blank=True
    )

    cantidad_de_fertilizante_quimicos_nitrogenado = models.FloatField(
        validators=[
            MinValueValidator(0.01),
            MaxValueValidator(999999.99)
        ],
        null=True,
        blank=True
    )

    unidad_de_medida_quimicos_nitrogenado = models.CharField(
        max_length=20,
        null=True,
        blank=True
    )

    cantidad_de_fertilizante_quimicos_fosfatado = models.FloatField(
        validators=[
            MinValueValidator(0.01),
            MaxValueValidator(999999.99)
        ],
        null=True,
        blank=True
    )

    unidad_de_medida_quimicos_fosfatado = models.CharField(
        max_length=20,
        null=True,
        blank=True
    )

    cantidad_de_fertilizante_quimicos_potasico = models.FloatField(
        validators=[
            MinValueValidator(0.01),
            MaxValueValidator(999999.99)
        ],
        null=True,
        blank=True
    )

    unidad_de_medida_quimicos_potasico = models.CharField(
        max_length=20,
        null=True,
        blank=True
    )

    # Plaguicidas
    uso_de_plaguicidas = models.BooleanField(null=True, blank=True)

    uso_de_plaguicidas_organicos = models.BooleanField(
        null=True,
        blank=True
    )

    cantidad_de_plaguicida_organico = models.FloatField(
        validators=[
            MinValueValidator(0.01),
            MaxValueValidator(999999.99)
        ],
        null=True,
        blank=True
    )

    unidad_de_medida_plaguicida_organico = models.CharField(
        max_length=20,
        null=True,
        blank=True
    )

    uso_de_plaguicidas_quimicos = models.BooleanField(
        null=True,
        blank=True
    )

    cantidad_de_plaguicida_quimicos_herbicida = models.FloatField(
        validators=[
            MinValueValidator(0.01),
            MaxValueValidator(999999.99)
        ],
        null=True,
        blank=True
    )

    unidad_de_medida_quimicos_herbicida = models.CharField(
        max_length=20,
        null=True,
        blank=True
    )

    color_de_la_etiqueta_herbicida = models.CharField(
        max_length=15,
        null=True,
        blank=True
    )

    cantidad_de_plaguicida_quimicos_insecticida = models.FloatField(
        validators=[
            MinValueValidator(0.01),
            MaxValueValidator(999999.99)
        ],
        null=True,
        blank=True
    )

    unidad_de_medida_quimicos_insecticida = models.CharField(
        max_length=20,
        null=True,
        blank=True
    )

    color_de_la_etiqueta_insecticida = models.CharField(
        max_length=15,
        null=True,
        blank=True
    )

    cantidad_de_plaguicida_quimicos_fungicida = models.FloatField(
        validators=[
            MinValueValidator(0.01),
            MaxValueValidator(999999.99)
        ],
        null=True,
        blank=True
    )

    unidad_de_medida_quimicos_fungicida = models.CharField(
        max_length=20,
        null=True,
        blank=True
    )

    color_de_la_etiqueta_fungicida = models.CharField(
        max_length=15,
        null=True,
        blank=True
    )

    cantidad_de_plaguicida_quimicos_otros = models.FloatField(
        validators=[
            MinValueValidator(0.01),
            MaxValueValidator(999999.99)
        ],
        null=True,
        blank=True
    )

    unidad_de_medida_quimicos_otros = models.CharField(
        max_length=20,
        null=True,
        blank=True
    )

    color_de_la_etiqueta_otros = models.CharField(
        max_length=15,
        null=True,
        blank=True
    )

    # Trabajadores
    trabajadores_ocasionales_contratados = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(9999)],
        null=True,
        blank=True
    )

    trabajadores_familiares = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(9999)],
        null=True,
        blank=True
    )

    # Publicación
    # En el CSV también contiene nombres de cultivos
    clave_de_cultivo_publicacion = models.CharField(
        max_length=100,
        null=True,
        blank=True
    )

    # Ventas derivadas
    ventas_full_tabaco = models.FloatField(null=True, blank=True)
    ventas_tabaco = models.FloatField(null=True, blank=True)
    ventas_bonche = models.FloatField(null=True, blank=True)
    ventas_bouquet = models.FloatField(null=True, blank=True)
    
    # Variables Estadísticas
    total_nacional = models.FloatField(null=True, blank=True)
    factor_de_expansion = models.FloatField(null=True, blank=True)

    def get_atributos_incoherentes():
        return ["total_nacional"]
    
    def get_lista_alias():
        return {
            "numero_de_linea": ["ft_numl"],
            "clave_de_cultivo_campo": ["rc_clacul"],
            "numero_de_terreno": ["ft_numt"],
            "condicion_de_cultivo_campo": ["ft_k716"],
            "fecha_de_siembra_mes": ["ft_k717"],
            "fecha_de_siembra_ano": ["ft_k718"],
            "mes_de_cosecha": ["ft_k719"],
            "superficie_sembrada_hectareas": ["ft_k720ha"],
            "superficie_cosechada_hectareas": ["ft_k721ha"],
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
            "uso_de_fertilizantes": ["ft_aferti"],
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
            "uso_de_plaguicidas": ["ft_apliplagui"],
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
            "trabajadores_ocasionales_contratados": ["ft_trabocacont"],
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
    identificador = models.ForeignKey(Identificador, null = False,  on_delete = models.DO_NOTHING)
    anyo = models.IntegerField(verbose_name= "Año" , validators= [MinValueValidator(1),MaxValueValidator(9999)], null=True)
    superficie_hectareas = models.FloatField(
        validators=[MinValueValidator(0.01), MaxValueValidator(99999999.99)],
        verbose_name='Superficie en hectáreas'
    )

    # Inventario de Ganado Ovino
    total_ganado = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(15000)],
        verbose_name='Total de ganado ovino'
    )
    ganado_menor_6_meses = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(15000)],
        verbose_name='Ganado de menos de 6 meses de edad'
    )
    ganado_mayor_6_meses = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(15000)],
        verbose_name='Ganado de 6 meses y más de edad'
    )

    # Clasificación por Región
    sierra = models.CharField(max_length=20, null=True, blank=True)
    costa = models.CharField(max_length=20, null=True, blank=True)
    amazonia = models.CharField(max_length=20, null=True, blank=True)
    zona_no_delimitada = models.CharField(max_length=20, null=True, blank=True)

    # Variables Estadísticas y Totales
    total_nacional = models.FloatField(null=True, blank=True, verbose_name='Total Nacional')
    factor_expansion = models.FloatField(null=True, blank=True, verbose_name='Factor de expansión')

    def get_atributos_incoherentes():
        return ["total_nacional"]
    def get_lista_alias():
        return {
            "superficie_hectareas": ["gv_superficie_ha"],
            "total_ganado": ["gv_k1001"],
            "ganado_menor_6_meses": ["gv_k1002"],
            "ganado_mayor_6_meses": ["gv_k1003"],
            "sierra": ["gv_trs"],
            "costa": ["gv_trc"],
            "amazonia": ["gv_tro"],
            "zona_no_delimitada": ["gv_znd"],
            "total_nacional": ["gv_tn"],
            "factor_expansion": ["fact_exp_fin"],
        }

class GanadoPorcino(models.Model):
    identificador = models.ForeignKey(Identificador, null = False,  on_delete = models.DO_NOTHING)
    anyo = models.IntegerField(verbose_name= "Año" , validators= [MinValueValidator(1),MaxValueValidator(9999)], null=True)
    # Superficie
    superficie_hectareas = models.FloatField(
        validators=[MinValueValidator(0.01), MaxValueValidator(99999.99)],
        verbose_name='Superficie en hectáreas'
    )

    # Resumen Anual Ganado (Totales Anuales)
    total_anual_ganado = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(999999)],
        verbose_name='Total anual de ganado'
    )
    total_anual_ganado_menor_2_meses = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(999999)],
        verbose_name='Total anual de menos de 2 meses'
    )
    total_anual_ganado_mayor_2_meses = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(999999)],
        verbose_name='Total anual de 2 meses y más'
    )

    # Inventario Actual
    total_ganado_actual = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(60000)],
        verbose_name='Total ganado actual'
    )
    ganado_menor_2_meses = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(60000)],
        verbose_name='De menos de 2 meses'
    )
    ganado_mayor_2_meses = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(60000)],
        verbose_name='De 2 meses y más'
    )

    # Detalle por Raza
    total_ganado_por_raza = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(60000)],
        verbose_name='Total ganado por raza'
    )
    ganado_de_raza_pura = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(60000)],
        verbose_name='De raza pura'
    )
    ganado_mestizo = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(60000)],
        verbose_name='Mestizo'
    )
    ganado_criollo = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(600)],
        verbose_name='Criollo'
    )

    # Reproducción
    total_ganado_destinado_reproduccion = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(6000)],
        verbose_name='Total destinado a reproducción'
    )
    machos_reproductores = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(600)],
        verbose_name='Machos reproductores'
    )
    hembras_reproductoras = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(6000)],
        verbose_name='Hembras reproductoras'
    )
    forma_de_reproduccion = models.CharField(
        max_length=40, null=True, blank=True, verbose_name='Forma de reproducción'
    )

    # Alimentación (Porcentajes)
    porcentaje_alimento_comun = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        verbose_name='Porcentaje alimento común'
    )
    porcentaje_sobrealimentacion = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        verbose_name='Porcentaje sobrealimentación'
    )
    porcentaje_desechos = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        verbose_name='Porcentaje desechos'
    )

    # Sanidad y Manejo
    aplico_vacuna = models.CharField(
        max_length=20, null=True, blank=True, verbose_name='Aplicó vacuna'
    )
    entidad_que_vacuno = models.CharField(
        max_length=20, null=True, blank=True, verbose_name='Entidad que vacunó'
    )
    es_plantel_porcino = models.CharField(
        max_length=20, null=True, blank=True, verbose_name='Es plantel'
    )
    control_de_enfermedades = models.CharField(
        max_length=20, null=True, blank=True, verbose_name='Control de enfermedades'
    )

    # Ventas
    total_ganado_vendido = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(60000)],
        verbose_name='Total ganado vendido'
    )

    # Clasificación por Región
    sierra = models.CharField(max_length=20, null=True, blank=True)
    costa = models.CharField(max_length=20, null=True, blank=True)
    amazonia = models.CharField(max_length=20, null=True, blank=True)
    zona_no_delimitada = models.CharField(max_length=20, null=True, blank=True)

    # Variables Estadísticas
    total_nacional = models.CharField(
        max_length=8, null=True, blank=True, verbose_name='Total Nacional'
    )
    factor_de_expansion = models.FloatField(null=True, blank=True, verbose_name='Factor de expansión')

    def get_lista_alias():
        return {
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
            "zona_no_delimitada": ["gp_znd"],
            
            # Variables Estadísticas
            "total_nacional": ["gp_tn"],
            "factor_de_expansion": ["fact_exp_fin"],
        }

    def get_atributos_incoherentes():
        return ["total_nacional"]
    
class GanadoVacuno(models.Model):
    identificador = models.ForeignKey(Identificador, null = False,  on_delete = models.DO_NOTHING)
    anyo = models.IntegerField(verbose_name= "Año" , validators= [MinValueValidator(1),MaxValueValidator(9999)], null=True)
    # Superficie
    superficie_hectareas = models.FloatField(
        validators=[MinValueValidator(0.01), MaxValueValidator(99999.99)],
        verbose_name='Superficie en hectáreas'
    )
    superficie_crianza_ganado_hectareas = models.FloatField(
        validators=[MinValueValidator(0.01), MaxValueValidator(99999.99)],
        verbose_name='Superficie de crianza para el ganado (hectáreas)'
    )

    # Dinámica Anual (Totales al año)
    terneros_machos_y_hembras = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(9999)],
        verbose_name='Número de terneros machos y hembras'
    )
    total_machos_al_ano = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(9999)],
        verbose_name='Total de machos al año'
    )
    total_terneros_al_ano = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(999)],
        verbose_name='Total de terneros al año'
    )
    total_toretes_al_ano = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(9999)],
        verbose_name='Total de toretes al año'
    )
    total_toros_al_ano = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(9999)],
        verbose_name='Total de toros al año'
    )
    total_hembras_al_ano = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(9999)],
        verbose_name='Total de hembras al año'
    )
    total_terneras_al_ano = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(999)],
        verbose_name='Total de terneras al año'
    )
    total_vaconas_al_ano = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(999)],
        verbose_name='Total de vaconas al año'
    )
    total_vacas_al_ano = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(9999)],
        verbose_name='Total de vacas al año'
    )

    # Inventario Actual
    inventario_machos_y_hembras = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(9999)],
        verbose_name='Machos y hembras (Actual)'
    )
    inventario_total_machos = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(9999)],
        verbose_name='Machos (Actual)'
    )
    inventario_terneros = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(999)],
        verbose_name='Terneros (Actual)'
    )
    inventario_toretes = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(999)],
        verbose_name='Toretes (Actual)'
    )
    inventario_toros = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(999)],
        verbose_name='Toros (Actual)'
    )
    inventario_total_hembras = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(9999)],
        verbose_name='Hembras (Actual)'
    )
    inventario_terneras = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(999)],
        verbose_name='Terneras (Actual)'
    )
    inventario_vaconas = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(999)],
        verbose_name='Vaconas (Actual)'
    )
    inventario_vacas = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(9999)],
        verbose_name='Vacas (Actual)'
    )
    total_ganado = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(9999)],
        verbose_name='Total ganado'
    )

    # Propiedad y Propósito del Ganado
    total_ganado_propio = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(9999)],
        verbose_name='Total ganado propio'
    )
    ganado_propio_leche = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(60000)],
        verbose_name='Ganado propio leche'
    )
    ganado_propio_carne = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(9999)],
        verbose_name='Ganado propio carne'
    )
    ganado_propio_doble_proposito = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(9999)],
        verbose_name='Ganado propio doble propósito'
    )

    total_ganado_ajeno = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(9999)],
        verbose_name='Total ganado ajeno'
    )
    ganado_ajeno_leche = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(999)],
        verbose_name='Ganado ajeno leche'
    )
    ganado_ajeno_carne = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(9999)],
        verbose_name='Ganado ajeno carne'
    )
    ganado_ajeno_doble_proposito = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(999)],
        verbose_name='Ganado ajeno doble propósito'
    )
    ganado_ajeno_no_sabe = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(999)],
        verbose_name='Ganado ajeno no sabe'
    )

    # Detalle por Raza
    total_machos_hembras_raza = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(9999)],
        verbose_name='Machos y hembras por raza'
    )
    ganado_brown_swiss = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(999)],
        verbose_name='Ganado brown swiss'
    )
    ganado_brahman = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(9999)],
        verbose_name='Ganado brahmán'
    )
    ganado_holstein = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(9999)],
        verbose_name='Ganado holstein'
    )
    ganado_jersey = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(999)],
        verbose_name='Ganado jersey'
    )
    ganado_girolando = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(999)],
        verbose_name='Ganado girolando'
    )
    ganado_gyr = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(999)],
        verbose_name='Ganado gyr'
    )
    ganado_charolains = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(999)],
        verbose_name='Ganado charolains'
    )
    ganado_angus = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(999)],
        verbose_name='Ganado angus'
    )
    ganado_mestizo = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(9999)],
        verbose_name='Ganado mestizo'
    )
    ganado_criollo = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(999)],
        verbose_name='Ganado criollo'
    )
    ganado_otra_raza = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(9999)],
        verbose_name='Ganado otra raza'
    )

    # Sanidad y Manejo
    vacunacion_agrocalidad = models.CharField(max_length=20, null=True, blank=True, verbose_name='Vacunación AGROCALIDAD')
    ganado_vacunado = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(9999)],
        verbose_name='Ganado vacunado'
    )
    principal_enfermedad = models.CharField(max_length=40, null=True, blank=True, verbose_name='Principal enfermedad')
    ganado_enfermo = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(999)],
        verbose_name='Ganado enfermo'
    )
    control_de_enfermedades = models.CharField(max_length=20, null=True, blank=True, verbose_name='Control de enfermedades')
    aplico_otra_vacuna = models.CharField(max_length=20, null=True, blank=True, verbose_name='Aplicó otra vacuna')
    entidad_que_vacuno = models.CharField(max_length=20, null=True, blank=True, verbose_name='Entidad que vacunó')
    
    # Servicios Veterinarios
    servicios_veterinarios_reproduccion = models.CharField(max_length=20, null=True, blank=True)
    servicios_veterinarios_procedimientos_quirurgicos = models.CharField(max_length=20, null=True, blank=True)
    servicios_veterinarios_medicina_preventiva_vacunas = models.CharField(max_length=20, null=True, blank=True)
    servicios_veterinarios_medicina_preventiva_parasitos = models.CharField(max_length=20, null=True, blank=True)
    servicios_veterinarios_aplicacion_hormonas = models.CharField(max_length=20, null=True, blank=True)
    servicios_veterinarios_otro_tipo = models.CharField(max_length=20, null=True, blank=True)
    servicios_veterinarios_otro_descripcion = models.CharField(max_length=25, null=True, blank=True)

    # Alimentación (Porcentajes)
    alimentacion_pasto = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        verbose_name='Alimentación pasto'
    )
    alimentacion_sobrealimento = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        verbose_name='Alimentación sobrealimento'
    )

    # Reproducción Detalle
    ganado_destinado_a_la_reproduccion = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(9999)],
        verbose_name='Ganado destinado a la reproducción'
    )
    machos_destinados_a_la_reproduccion = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(999)],
        verbose_name='Machos destinados a la reproducción'
    )
    hembras_destinadas_a_la_reproduccion = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(9999)],
        verbose_name='Hembras destinadas a la reproducción'
    )
    reproduccion_de_ganado = models.CharField(max_length=20, null=True, blank=True, verbose_name='Reproducción de ganado')
    forma_de_reproduccion_del_ganado = models.CharField(max_length=40, null=True, blank=True, verbose_name='Forma de reproducción')
    vacas_prenadas = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(9999)],
        verbose_name='Vacas preñadas'
    )

    # Ordeño y Producción de Leche
    ordeno_vacas = models.CharField(max_length=20, null=True, blank=True, verbose_name='Ordeñó vacas')
    vacas_ordenadas = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(999)],
        verbose_name='Vacas ordeñadas'
    )
    vacas_ajenas_ordenadas = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(99)],
        verbose_name='Vacas ajenas ordeñadas'
    )
    litros_de_leche_propio = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(40000)],
        verbose_name='Litros de leche propio'
    )
    litros_de_leche_ajeno = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(400)],
        verbose_name='Litros de leche ajeno'
    )
    sistema_de_ordeno = models.CharField(max_length=20, null=True, blank=True, verbose_name='Sistema de ordeño')
    
    # Destino de la Leche
    venta_de_leche = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(40000)],
        verbose_name='Venta de leche'
    )
    destino_centro_de_acopio = models.CharField(max_length=20, null=True, blank=True, verbose_name='Centro de acopio')
    destino_a_la_industria = models.CharField(max_length=20, null=True, blank=True, verbose_name='A la industria')
    destino_otro = models.CharField(max_length=20, null=True, blank=True, verbose_name='Otro')
    consumo_de_leche = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(400)],
        verbose_name='Consumo de leche'
    )
    alimentacion_al_balde = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(400)],
        verbose_name='Alimentación al balde'
    )
    procesada_en_los_terrenos = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(4000)],
        verbose_name='Procesada en los terrenos'
    )
    perdida_o_desperdicio_de_leche = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(4000)],
        verbose_name='Pérdida o desperdicio de leche'
    )
    destinada_a_otros_fines = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(99)],
        verbose_name='Destinada a otros fines'
    )
    venta_de_litro_de_leche = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(40000)],
        verbose_name='Venta de litro de leche'
    )

    # Clasificación por Región
    sierra = models.CharField(max_length=20, null=True, blank=True)
    costa = models.CharField(max_length=20, null=True, blank=True)
    amazonia = models.CharField(max_length=20, null=True, blank=True)
    zona_no_delimitada = models.CharField(max_length=20, null=True, blank=True)

    # Totales y Variables Estadísticas
    total_nacional = models.CharField(max_length=8, null=True, blank=True)
    total_vacas_ordenadas = models.FloatField(
        validators=[MinValueValidator(1), MaxValueValidator(99999.99)],
        verbose_name='Total vacas ordeñadas'
    )
    total_litros_de_leche = models.FloatField(
        validators=[MinValueValidator(1), MaxValueValidator(99999.99)],
        verbose_name='Total litros de leche'
    )
    factor_de_expansion = models.FloatField(null=True, blank=True, verbose_name='Factor de expansión')
    
    def get_lista_alias():
        return {
            "superficie_hectareas": ["gl_superficie_ha"],
            "superficie_crianza_ganado_hectareas": ["gl_supcrianza_ha"],
            
            "terneros_machos_y_hembras": ["gl_ntmyh_ta"],
            "total_machos_al_ano": ["gl_totmachos_ta"],
            "total_terneros_al_ano": ["gl_terneros_ta"],
            "total_toretes_al_ano": ["gl_toretes_ta"],
            "total_toros_al_ano": ["gl_toros_ta"],
            "total_hembras_al_ano": ["gl_tothembras_ta"],
            "total_terneras_al_ano": ["gl_terneras_ta"],
            "total_vaconas_al_ano": ["gl_vaconas_ta"],
            "total_vacas_al_ano": ["gl_vacas_ta"],
            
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
            "zona_no_delimitada": ["gl_znd"],
            
            "total_nacional": ["gl_tn"],
            "total_vacas_ordenadas": ["vacas_ordenadas"],
            "total_litros_de_leche": ["litros_ordeñados"],
            "factor_de_expansion": ["fact_exp_fin"],
        }
    
    def get_atributos_incoherentes():
        return ["total_nacional"]

class MovimientoGanado(models.Model):
    identificador = models.ForeignKey(Identificador, null = False,  on_delete = models.DO_NOTHING)
    anyo = models.IntegerField(verbose_name= "Año" , validators= [MinValueValidator(1),MaxValueValidator(9999)], null=True)
    # Movimiento por Tipo (Inventario/Altas/Bajas dependiendo del tipo de movimiento que defina la línea)
    machos_y_hembras = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(1000)],
        verbose_name='Machos y hembras'
    )
    terneros = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(1000)],
        verbose_name='Terneros'
    )
    toretes = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(1000)],
        verbose_name='Toretes'
    )
    toros = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(100)],
        verbose_name='Toros'
    )
    terneras = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(100)],
        verbose_name='Terneras'
    )
    vaconas = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(100)],
        verbose_name='Vaconas'
    )
    vacas = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(100)],
        verbose_name='Vacas'
    )

    # Clasificación por Región
    sierra = models.CharField(max_length=20, null=True, blank=True, verbose_name='Sierra')
    costa = models.CharField(max_length=20, null=True, blank=True, verbose_name='Costa')
    amazonia = models.CharField(max_length=20, null=True, blank=True, verbose_name='Amazonía')
    zona_no_delimitada = models.CharField(max_length=20, null=True, blank=True, verbose_name='Zona no Delimitada')
    
    # Totales y Estadísticas Agregadas
    total_nacional = models.CharField(max_length=8, null=True, blank=True, verbose_name='Total Nacional')
    
    total_nacidos_vivos = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(99999999)],
        verbose_name='Total nacidos vivos'
    )
    subtotal_machos = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(99999999)],
        verbose_name='Subtotal machos'
    )
    subtotal_hembras = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(99999999)],
        verbose_name='Subtotal hembras'
    )
    total_de_machos_y_hembras = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(99999999)],
        verbose_name='Total de machos y hembras'
    )
    
    # Variable Estadística
    factor_de_expansion = models.FloatField(null=True, blank=True, verbose_name='Factor de expansión')
    
    def get_lista_alias():
        return {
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
            "zona_no_delimitada": ["vm_znd"],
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
    identificador = models.ForeignKey(Identificador, null = False,  on_delete = models.DO_NOTHING)
    anyo = models.IntegerField(verbose_name= "Año" , validators= [MinValueValidator(1),MaxValueValidator(9999)], null=True)
    # Superficie
    superficie_hectareas = models.FloatField(
        validators=[MinValueValidator(1.0), MaxValueValidator(99999.99)],
        verbose_name='Superficie en hectáreas'
    )

    # Inventario de Otras Especies
    ganado_asnal = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(100)],
        verbose_name='Ganado Asnal',
        null=True, blank=True
    )
    ganado_caballar = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(100)],
        verbose_name='Ganado Caballar',
        null=True, blank=True
    )
    ganado_mular = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(99)],
        verbose_name='Ganado Mular',
        null=True, blank=True
    )
    ganado_caprino = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(100)],
        verbose_name='Ganado Caprino',
        null=True, blank=True
    )

    # Clasificación por Región
    sierra = models.CharField(max_length=20, null=True, blank=True, verbose_name='Sierra')
    costa = models.CharField(max_length=20, null=True, blank=True, verbose_name='Costa')
    amazonia = models.CharField(max_length=20, null=True, blank=True, verbose_name='Amazonía')
    zona_no_delimitada = models.CharField(max_length=20, null=True, blank=True, verbose_name='Zona no delimitada')

    # Totales y Variables Estadísticas
    total_nacional = models.CharField(max_length=8, null=True, blank=True, verbose_name='Total Nacional')
    factor_de_expansion = models.FloatField(null=True, blank=True, verbose_name='Factor de expansión')

    def get_lista_alias():
        return {
            "superficie_hectareas": ["oe_superficie_ha"],
            "ganado_asnal": ["oe_k1101"],
            "ganado_caballar": ["oe_k1102"],
            "ganado_mular": ["oe_k1103"],
            "ganado_caprino": ["oe_k1104"],
            "sierra": ["oe_trs"],
            "costa": ["oe_trc"],
            "amazonia": ["oe_tro"],
            "zona_no_delimitada": ["oe_znd"],
            "total_nacional": ["oe_tn"],
            "factor_de_expansion": ["fact_exp_fin"],
        }
    
    def get_atributos_incoherentes():
        return ["total_nacional"]
    
class PastoCultivado(models.Model):
    identificador = models.ForeignKey(Identificador, null = False,  on_delete = models.DO_NOTHING)
    anyo = models.IntegerField(verbose_name= "Año" , validators= [MinValueValidator(1),MaxValueValidator(9999)], null=True)
    # Detalles del Terreno y Cultivo
    numero_de_linea = models.CharField(max_length=2, null=True, blank=True, verbose_name='Línea')
    clave_de_cultivo_campo = models.CharField(max_length=30, null=True, blank=True, verbose_name='Clave de cultivo_campo')
    numero_de_terreno = models.CharField(max_length=2, null=True, blank=True, verbose_name='Número de terreno')
    condicion_de_cultivo_campo = models.CharField(max_length=1, null=True, blank=True, verbose_name='Condición de cultivo_campo')
    
    # Superficies (en Hectáreas)
    superficie_plantada_hectareas = models.FloatField(
        validators=[MinValueValidator(0.01), MaxValueValidator(99999.99)],
        verbose_name='Superficie plantada (hectáreas)'
    )

    # Drenaje
    sistema_de_drenaje = models.CharField(max_length=30, null=True, blank=True, verbose_name='Sistema de drenaje')
    porcentaje_cubre_sistema_drenaje = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(100)],
        verbose_name='Porcentaje que cubre el sistema de drenaje'
    )

    # Riego
    uso_de_riego = models.CharField(max_length=30, null=True, blank=True, verbose_name='Uso de riego')
    superficie_regada_hectareas = models.FloatField(
        validators=[MinValueValidator(0.01), MaxValueValidator(99999.99)],
        verbose_name='Superficie regada (hectáreas)'
    )
    riego_surcos_porcentaje = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(100)],
        verbose_name='Riego por surcos (%)'
    )
    riego_aspersion_porcentaje = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(100)],
        verbose_name='Riego por aspersión (%)'
    )
    riego_microaspersion_porcentaje = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(100)],
        verbose_name='Riego por microaspersión (%)'
    )
    riego_goteo_porcentaje = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(100)],
        verbose_name='Riego por goteo (%)'
    )
    riego_nebulizacion_porcentaje = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(100)],
        verbose_name='Riego por nebulización (%)'
    )
    riego_otro_porcentaje = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(100)],
        verbose_name='Riego por otro medio (%)'
    )

    # Uso de Fertilizantes
    uso_de_fertilizantes = models.CharField(max_length=30, null=True, blank=True, verbose_name='Uso de fertilizantes')
    uso_de_fertilizantes_organicos = models.CharField(max_length=30, null=True, blank=True, verbose_name='Uso de fertilizantes orgánicos')
    
    # Orgánicos
    cantidad_de_fertilizante_organico_estiercoles = models.FloatField(
        validators=[MinValueValidator(0.01), MaxValueValidator(9999.99)],
        verbose_name='Cantidad de fertilizante orgánico - estiércoles'
    )
    unidad_de_medida_estiercoles = models.CharField(max_length=30, null=True, blank=True, verbose_name='Unidad de medida estiércoles')
    
    cantidad_de_fertilizante_organico_fermentados = models.FloatField(
        validators=[MinValueValidator(0.01), MaxValueValidator(99999.99)],
        verbose_name='Cantidad de fertilizante orgánico - fermentados'
    )
    unidad_de_medida_fermentados = models.CharField(max_length=30, null=True, blank=True, verbose_name='Unidad de medida fermentados')
    
    cantidad_de_fertilizante_organico_liquidos = models.FloatField(
        validators=[MinValueValidator(0.01), MaxValueValidator(9999.99)],
        verbose_name='Cantidad de fertilizante orgánico - líquidos'
    )
    unidad_de_medida_liquidos = models.CharField(max_length=30, null=True, blank=True, verbose_name='Unidad de medida líquidos')
    
    # Químicos
    uso_de_fertilizantes_quimicos = models.CharField(max_length=30, null=True, blank=True, verbose_name='Uso de fertilizantes químicos')
    
    cantidad_de_fertilizante_quimicos_npk = models.FloatField(
        validators=[MinValueValidator(0.01), MaxValueValidator(9999999.99)],
        verbose_name='Cantidad de fertilizante químico - NPK'
    )
    unidad_de_medida_quimicos_npk = models.CharField(max_length=30, null=True, blank=True, verbose_name='Unidad de medida NPK')
    
    cantidad_de_fertilizante_quimicos_nitrogenado = models.FloatField(
        validators=[MinValueValidator(0.01), MaxValueValidator(9999999.99)],
        verbose_name='Cantidad de fertilizante químico - Nitrogenado'
    )
    unidad_de_medida_quimicos_nitrogenado = models.CharField(max_length=30, null=True, blank=True, verbose_name='Unidad de medida Nitrogenado')
    
    cantidad_de_fertilizante_quimicos_fosfatado = models.FloatField(
        validators=[MinValueValidator(0.01), MaxValueValidator(99999.99)],
        verbose_name='Cantidad de fertilizante químico - Fosfatado'
    )
    unidad_de_medida_quimicos_fosfatado = models.CharField(max_length=30, null=True, blank=True, verbose_name='Unidad de medida Fosfatado')
    
    cantidad_de_fertilizante_quimicos_potasico = models.FloatField(
        validators=[MinValueValidator(0.01), MaxValueValidator(9999999.99)],
        verbose_name='Cantidad de fertilizante químico - Potásico'
    )
    unidad_de_medida_quimicos_potasico = models.CharField(max_length=30, null=True, blank=True, verbose_name='Unidad de medida Potásico')

    # Plaguicidas
    uso_de_plaguicidas = models.CharField(max_length=30, null=True, blank=True, verbose_name='Uso de plaguicidas')
    uso_de_plaguicidas_organicos = models.CharField(max_length=30, null=True, blank=True, verbose_name='Uso de plaguicidas orgánicos')
    
    cantidad_de_plaguicida_organico = models.FloatField(
        validators=[MinValueValidator(0.01), MaxValueValidator(99999.99)],
        verbose_name='Cantidad de plaguicida orgánico'
    )
    unidad_de_medida_plaguicida_organico = models.CharField(max_length=30, null=True, blank=True, verbose_name='Unidad de medida plaguicida orgánico')
    
    uso_de_plaguicidas_quimicos = models.CharField(max_length=30, null=True, blank=True, verbose_name='Uso de plaguicidas químicos')
    
    cantidad_de_plaguicida_quimico_herbicida = models.FloatField(
        validators=[MinValueValidator(0.01), MaxValueValidator(9999.99)],
        verbose_name='Cantidad de plaguicida químico - herbicida'
    )
    unidad_de_medida_quimico_herbicida = models.CharField(max_length=30, null=True, blank=True, verbose_name='Unidad de medida herbicida')
    color_de_etiqueta_herbicida = models.CharField(max_length=30, null=True, blank=True, verbose_name='Color etiqueta herbicida')

    cantidad_de_plaguicida_quimico_insecticida = models.FloatField(
        validators=[MinValueValidator(0.01), MaxValueValidator(9999.99)],
        verbose_name='Cantidad de plaguicida químico - insecticida'
    )
    unidad_de_medida_quimico_insecticida = models.CharField(max_length=30, null=True, blank=True, verbose_name='Unidad de medida insecticida')
    color_de_etiqueta_insecticida = models.CharField(max_length=30, null=True, blank=True, verbose_name='Color etiqueta insecticida')

    cantidad_de_plaguicida_quimico_fungicida = models.FloatField(
        validators=[MinValueValidator(0.01), MaxValueValidator(99999.99)],
        verbose_name='Cantidad de plaguicida químico - fungicida'
    )
    unidad_de_medida_quimico_fungicida = models.CharField(max_length=30, null=True, blank=True, verbose_name='Unidad de medida fungicida')
    color_de_etiqueta_fungicida = models.CharField(max_length=30, null=True, blank=True, verbose_name='Color etiqueta fungicida')

    cantidad_de_plaguicida_quimico_otros = models.FloatField(
        validators=[MinValueValidator(0.01), MaxValueValidator(99.99)],
        verbose_name='Cantidad de plaguicida químico - otros'
    )
    unidad_de_medida_quimico_otros = models.CharField(max_length=30, null=True, blank=True, verbose_name='Unidad de medida otros')
    color_de_etiqueta_otros = models.CharField(max_length=30, null=True, blank=True, verbose_name='Color etiqueta otros')

    # Trabajadores
    trabajadores_ocasionales_contratados = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(9999)],
        verbose_name='Trabajadores Ocasionales contratados'
    )
    trabajadores_familiares = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(99)],
        verbose_name='Trabajadores Familiares'
    )

    # Clasificación por Región y Cultivos
    clave_de_cultivo_publicacion = models.CharField(max_length=8, null=True, blank=True, verbose_name='Clave de cultivo (publicación)')
    sierra = models.CharField(max_length=20, null=True, blank=True)
    costa = models.CharField(max_length=20, null=True, blank=True)
    amazonia = models.CharField(max_length=20, null=True, blank=True)
    zona_no_delimitada = models.CharField(max_length=20, null=True, blank=True, verbose_name='Zona no Delimitada')
    
    codigo_pasto_brachiaria = models.CharField(max_length=8, null=True, blank=True, verbose_name='Código de pasto - Brachiaria')
    codigo_pasto_gramalote = models.CharField(max_length=8, null=True, blank=True, verbose_name='Código de pasto - Gramalote')
    codigo_pasto_miel = models.CharField(max_length=8, null=True, blank=True, verbose_name='Código de pasto - Pasto miel')
    codigo_pasto_saboya = models.CharField(max_length=8, null=True, blank=True, verbose_name='Código de pasto - Saboya')
    codigo_pasto_otros = models.CharField(max_length=8, null=True, blank=True, verbose_name='Código de pasto - Otros pastos')
    codigo_pasto_mixto = models.CharField(max_length=8, null=True, blank=True, verbose_name='Código de pasto - Pasto mixto')

    # Totales y Estadísticas Generales
    total_nacional_cadena = models.CharField(max_length=8, null=True, blank=True, verbose_name='Total Nacional (Cadena)')
    total_nacional_numerico = models.FloatField(
        validators=[MinValueValidator(0.01), MaxValueValidator(99999.99)],
        null=True, blank=True, verbose_name='Total Nacional'
    )
    factor_de_expansion = models.FloatField(null=True, blank=True, verbose_name='Factor de expansión')
    
    def get_lista_alias():
        return {
            "numero_de_linea": ["cp_numl"],
            "clave_de_cultivo_campo": ["rc_clacul"],
            "numero_de_terreno": ["cp_numt"],
            "condicion_de_cultivo_campo": ["cp_k404"],
            "superficie_plantada_hectareas": ["cp_k409ha"],
            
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
            
            "uso_de_fertilizantes": ["cp_aferti"],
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
            
            "uso_de_plaguicidas": ["cp_apliplagui"],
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
            
            "trabajadores_ocasionales_contratados": ["cp_trabocacont"],
            "trabajadores_familiares": ["cp_trabfami"],
            
            "clave_de_cultivo_publicacion": ["pc_nclavr"],
            "sierra": ["pc_trs"],
            "costa": ["pc_trc"],
            "amazonia": ["pc_tro"],
            "zona_no_delimitada": ["pc_znd"],
            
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
    identificador = models.ForeignKey(Identificador, null = False,  on_delete = models.DO_NOTHING)
    anyo = models.IntegerField(verbose_name= "Año" , validators= [MinValueValidator(1),MaxValueValidator(9999)], null=True)
    # Detalle de Terreno y Cultivo
    numero_de_linea = models.CharField(max_length=2, null=True, blank=True, verbose_name='Línea')
    clave_de_cultivo_campo = models.CharField(max_length=250, null=True, blank=True, verbose_name='Clave de cultivo_campo')
    numero_de_terreno = models.CharField(max_length=2, null=True, blank=True, verbose_name='Número de terreno')
    
    # Superficie Específica (hectáreas)
    superficie_hectareas = models.FloatField(
        validators=[MinValueValidator(0.01), MaxValueValidator(99999.99)],
        verbose_name='Superficie en hectáreas'
    )
    
    # Categoría y Tenencia
    categoria = models.CharField(max_length=30, null=True, blank=True, verbose_name='Categoría')
    forma_de_tenencia = models.CharField(max_length=30, null=True, blank=True, verbose_name='Forma de tenencia')
    
    # Región
    sierra = models.CharField(max_length=20, null=True, blank=True, verbose_name='Sierra')
    costa = models.CharField(max_length=20, null=True, blank=True, verbose_name='Costa')
    amazonia = models.CharField(max_length=20, null=True, blank=True, verbose_name='Amazonía')
    zona_no_delimitada = models.CharField(max_length=20, null=True, blank=True, verbose_name='Zona no Delimitada')
    
    # Detalle de Usos del Suelo (Identificados en el metadato como Cadena)
    uso_cultivos_permanentes_hectareas = models.CharField(max_length=8, null=True, blank=True, verbose_name='Cultivos Permanentes (Ha)')
    uso_cultivos_transitorios_hectareas = models.CharField(max_length=8, null=True, blank=True, verbose_name='Cultivos Transitorios (Ha)')
    uso_barbecho_hectareas = models.CharField(max_length=8, null=True, blank=True, verbose_name='Barbecho (Ha)')
    uso_descanso_hectareas = models.CharField(max_length=8, null=True, blank=True, verbose_name='Descanso (Ha)')
    uso_pastos_cultivados_hectareas = models.CharField(max_length=8, null=True, blank=True, verbose_name='Pastos Cultivados (Ha)')
    uso_pastos_naturales_hectareas = models.CharField(max_length=8, null=True, blank=True, verbose_name='Pastos Naturales (Ha)')
    uso_paramos_hectareas = models.CharField(max_length=8, null=True, blank=True, verbose_name='Páramos (Ha)')
    uso_montes_y_bosques_naturales_hectareas = models.CharField(max_length=8, null=True, blank=True, verbose_name='Montes y Bosques Naturales (Ha)')
    uso_bosques_artificiales_hectareas = models.CharField(max_length=8, null=True, blank=True, verbose_name='Bosques Artificiales (Ha)')
    uso_otros_usos_hectareas = models.CharField(max_length=8, null=True, blank=True, verbose_name='Otros Usos (Ha)')
    
    # Agrupaciones de Usos
    uso_cultivos_transitorios_y_barbechos_hectareas = models.CharField(max_length=8, null=True, blank=True, verbose_name='Cultivos Transitorios y Barbechos (Ha)')
    uso_montes_y_bosques_hectareas = models.CharField(max_length=8, null=True, blank=True, verbose_name='Montes y Bosques (Ha)')
    
    # Totales Generales
    superficie_total = models.FloatField(
        validators=[MinValueValidator(0.01), MaxValueValidator(99999.99)],
        verbose_name='Superficie Total'
    )
    total_nacional_cadena = models.CharField(max_length=8, null=True, blank=True, verbose_name='Total Nacional')
    factor_de_expansion = models.FloatField(null=True, blank=True, verbose_name='Factor de expansión')
    
    def get_lista_alias():
        return {
            "numero_de_linea": ["su_numl"],
            "clave_de_cultivo_campo": ["rc_clacul"],
            "numero_de_terreno": ["su_numt"],
            "superficie_hectareas": ["su_k202ha"],
            "categoria": ["su_categoria"],
            "forma_de_tenencia": ["su_tenencia"],
            "sierra": ["ual_trs"],
            "costa": ["ual_trc"],
            "amazonia": ["ual_tro"],
            "zona_no_delimitada": ["ual_znd"],
            "uso_cultivos_permanentes_hectareas": ["us_k301ha"],
            "uso_cultivos_transitorios_hectareas": ["us_k302ha"],
            "uso_barbecho_hectareas": ["us_k303ha"],
            "uso_descanso_hectareas": ["us_k304ha"],
            "uso_pastos_cultivados_hectareas": ["us_k305ha"],
            "uso_pastos_naturales_hectareas": ["us_k306ha"],
            "uso_paramos_hectareas": ["us_k307ha"],
            "uso_montes_y_bosques_naturales_hectareas": ["us_k308ha"],
            "uso_bosques_artificiales_hectareas": ["us_k309ha"],
            "uso_otros_usos_hectareas": ["us_k310ha"],
            "uso_cultivos_transitorios_y_barbechos_hectareas": ["us_transiha"],
            "uso_montes_y_bosques_hectareas": ["us_montesha"],
            "superficie_total": ["supertotal"],
            "total_nacional_cadena": ["ual_tn"],
            "factor_de_expansion": ["fact_exp_fin"],
        }
    
    def get_atributos_incoherentes():
        return ["total_nacional_cadena"]

class VentaGanadoOvino(models.Model):
    identificador = models.ForeignKey(Identificador, null = False,  on_delete = models.DO_NOTHING)
    anyo = models.IntegerField(verbose_name= "Año" , validators= [MinValueValidator(1),MaxValueValidator(9999)], null=True)
    # Ventas Detalladas
    machos_menores_6_meses = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(99)],
        verbose_name='Número de cabezas de machos menores de 6 meses'
    )
    machos_mayores_6_meses = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(999)],
        verbose_name='Número de cabezas de machos mayores de 6 meses'
    )
    hembras_menores_6_meses = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(99)],
        verbose_name='Número de cabezas de hembras menores de 6 meses'
    )
    hembras_mayores_6_meses = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(999)],
        verbose_name='Número de cabezas de hembras mayores de 6 meses'
    )

    # Clasificación por Región
    sierra = models.CharField(max_length=20, null=True, blank=True, verbose_name='Sierra')
    costa = models.CharField(max_length=20, null=True, blank=True, verbose_name='Costa')
    amazonia = models.CharField(max_length=20, null=True, blank=True, verbose_name='Amazonía')
    zona_no_delimitada = models.CharField(max_length=20, null=True, blank=True, verbose_name='Zona no Delimitada')

    # Totales y Estadísticas Agregadas
    total_nacional = models.FloatField(
        validators=[MinValueValidator(1.0), MaxValueValidator(99999.99)],
        verbose_name='Total Nacional',
        null=True, blank=True
    )
    total_venta_menores = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(99999999)],
        verbose_name='Venta de menores'
    )
    total_venta_mayores = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(99999999)],
        verbose_name='Venta de mayores'
    )
    total_venta = models.FloatField(
        validators=[MinValueValidator(1.0), MaxValueValidator(99999.99)],
        verbose_name='Total de venta general'
    )
    
    # Variable Estadística
    factor_de_expansion = models.FloatField(null=True, blank=True, verbose_name='Factor de expansión')
    
    def get_lista_alias():
        return {
            "machos_menores_6_meses": ["vgo_ncventmamen6mes"],
            "machos_mayores_6_meses": ["vgo_ncventmamas6mes"],
            "hembras_menores_6_meses": ["vgo_ncventhemmen6mes"],
            "hembras_mayores_6_meses": ["vgo_ncventhemmas6mes"],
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
    identificador = models.ForeignKey(Identificador, null = False,  on_delete = models.DO_NOTHING)
    anyo = models.IntegerField(verbose_name= "Año" , validators= [MinValueValidator(1),MaxValueValidator(9999)], null=True)
    # Ventas Detalladas
    ventas_machos_menores_2_meses = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(99)],
        verbose_name='Ventas machos menores de 2 meses'
    )
    ventas_machos_mayores_2_meses = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(999)],
        verbose_name='Ventas machos mayores de 2 meses'
    )
    ventas_hembras_menores_2_meses = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(99)],
        verbose_name='Ventas hembras menores de 2 meses'
    )
    ventas_hembras_mayores_2_meses = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(999)],
        verbose_name='Ventas hembras mayores de 2 meses'
    )

    # Sacrificio
    total_sacrificados = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(99)],
        verbose_name='Total sacrificados'
    )

    # Totales de Venta Agrupados
    total_venta_menores = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(999)],
        verbose_name='Venta total de menores'
    )
    total_venta_mayores = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(999)],
        verbose_name='Venta total de mayores'
    )
    total_venta_general = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(999)],
        verbose_name='Total venta general'
    )

    # Clasificación por Región
    sierra = models.CharField(max_length=20, null=True, blank=True, verbose_name='Sierra')
    costa = models.CharField(max_length=20, null=True, blank=True, verbose_name='Costa')
    amazonia = models.CharField(max_length=20, null=True, blank=True, verbose_name='Amazonía')
    zona_no_delimitada = models.CharField(max_length=20, null=True, blank=True, verbose_name='Zona no Delimitada')

    # Totales y Variable Estadística
    total_nacional = models.CharField(max_length=8, null=True, blank=True, verbose_name='Total Nacional')
    factor_de_expansion = models.FloatField(null=True, blank=True, verbose_name='Factor de expansión')

    def get_lista_alias():
        return {
            "ventas_machos_menores_2_meses": ["vgp_ncventmamen2mes"],
            "ventas_machos_mayores_2_meses": ["vgp_ncventmamay2mes"],
            "ventas_hembras_menores_2_meses": ["vgp_ncventhemmen2mes"],
            "ventas_hembras_mayores_2_meses": ["vgp_ncventhemay2mes"],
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
    identificador = models.ForeignKey('Identificador', null=False, on_delete=models.DO_NOTHING)
    anyo = models.IntegerField(
        verbose_name="Año",
        validators=[MinValueValidator(1), MaxValueValidator(9999)],
        null=True
    )

    # =========================================================================
    # 1. MACHOS - MENORES A 1 AÑO (TERNEROS)
    # =========================================================================
    ventas_terneros_camal = models.IntegerField(
        null=True, blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(9999)],
        verbose_name='Número de cabezas terneros en Camal'
    )
    ventas_terneros_feria = models.IntegerField(
        null=True, blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(9999)],
        verbose_name='Número de cabezas terneros en Feria'
    )
    ventas_terneros_intermediario = models.IntegerField(
        null=True, blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(9999)],
        verbose_name='Número de cabezas terneros en Intermediario'
    )
    ventas_terneros = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(999)],
        verbose_name='Total de machos vendidos menores a 1 año (Terneros)'
    )
    precio_venta_terneros = models.FloatField(
        null=True, blank=True,
        verbose_name='Precio de venta terneros'
    )
    peso_venta_terneros = models.FloatField(
        null=True, blank=True,
        verbose_name='Peso promedio de venta terneros'
    )
    unidad_medida_terneros = models.IntegerField(
        null=True, blank=True,
        verbose_name='Unidad de medida terneros (1: Libra / 2: Kilogramo)'
    )

    # =========================================================================
    # 2. MACHOS - DE 1 A MENOS DE 2 AÑOS (TORETES)
    # =========================================================================
    ventas_toretes_camal = models.IntegerField(
        null=True, blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(9999)],
        verbose_name='Número de cabezas toretes en Camal'
    )
    ventas_toretes_feria = models.IntegerField(
        null=True, blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(9999)],
        verbose_name='Número de cabezas toretes en Feria'
    )
    ventas_toretes_intermediario = models.IntegerField(
        null=True, blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(9999)],
        verbose_name='Número de cabezas toretes en Intermediario'
    )
    ventas_toretes = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(9999)],
        verbose_name='Total de machos vendidos de 1 a menos de 2 años (Toretes)'
    )
    precio_venta_toretes = models.FloatField(
        null=True, blank=True,
        verbose_name='Precio de venta toretes'
    )
    peso_venta_toretes = models.FloatField(
        null=True, blank=True,
        verbose_name='Peso promedio de venta toretes'
    )
    unidad_medida_toretes = models.IntegerField(
        null=True, blank=True,
        verbose_name='Unidad de medida toretes (1: Libra / 2: Kilogramo)'
    )

    # =========================================================================
    # 3. MACHOS - DE 2 O MÁS AÑOS (TOROS)
    # =========================================================================
    ventas_toros_camal = models.IntegerField(
        null=True, blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(9999)],
        verbose_name='Número de cabezas toros en Camal'
    )
    ventas_toros_feria = models.IntegerField(
        null=True, blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(9999)],
        verbose_name='Número de cabezas toros en Feria'
    )
    ventas_toros_intermediario = models.IntegerField(
        null=True, blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(9999)],
        verbose_name='Número de cabezas toros en Intermediario'
    )
    ventas_toros = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(9999)],
        verbose_name='Total de machos vendidos de 2 o más años (Toros)'
    )
    precio_venta_toros = models.FloatField(
        null=True, blank=True,
        verbose_name='Precio de venta toros'
    )
    peso_venta_toros = models.FloatField(
        null=True, blank=True,
        verbose_name='Peso promedio de venta toros'
    )
    unidad_medida_toros = models.IntegerField(
        null=True, blank=True,
        verbose_name='Unidad de medida toros (1: Libra / 2: Kilogramo)'
    )

    # =========================================================================
    # 4. HEMBRAS - MENORES A 1 AÑO (TERNERAS)
    # =========================================================================
    ventas_terneras_camal = models.IntegerField(
        null=True, blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(9999)],
        verbose_name='Número de cabezas terneras en Camal'
    )
    ventas_terneras_feria = models.IntegerField(
        null=True, blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(9999)],
        verbose_name='Número de cabezas terneras en Feria'
    )
    ventas_terneras_intermediario = models.IntegerField(
        null=True, blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(9999)],
        verbose_name='Número de cabezas terneras en Intermediario'
    )
    ventas_terneras = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(999)],
        verbose_name='Total de hembras vendidas menores a 1 año (Terneras)'
    )
    precio_venta_terneras = models.FloatField(
        null=True, blank=True,
        verbose_name='Precio de venta terneras'
    )
    peso_venta_terneras = models.FloatField(
        null=True, blank=True,
        verbose_name='Peso promedio de venta terneras'
    )
    unidad_medida_terneras = models.IntegerField(
        null=True, blank=True,
        verbose_name='Unidad de medida terneras (1: Libra / 2: Kilogramo)'
    )

    # =========================================================================
    # 5. HEMBRAS - DE 1 A MENOS DE 2 AÑOS (VACONAS)
    # =========================================================================
    ventas_vaconas_camal = models.IntegerField(
        null=True, blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(9999)],
        verbose_name='Número de cabezas vaconas en Camal'
    )
    ventas_vaconas_feria = models.IntegerField(
        null=True, blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(9999)],
        verbose_name='Número de cabezas vaconas en Feria'
    )
    ventas_vaconas_intermediario = models.IntegerField(
        null=True, blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(9999)],
        verbose_name='Número de cabezas vaconas en Intermediario'
    )
    ventas_vaconas = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(999)],
        verbose_name='Total de hembras vendidas de 1 a menos de 2 años (Vaconas)'
    )
    precio_venta_vaconas = models.FloatField(
        null=True, blank=True,
        verbose_name='Precio de venta vaconas'
    )
    peso_venta_vaconas = models.FloatField(
        null=True, blank=True,
        verbose_name='Peso promedio de venta vaconas'
    )
    unidad_medida_vaconas = models.IntegerField(
        null=True, blank=True,
        verbose_name='Unidad de medida vaconas (1: Libra / 2: Kilogramo)'
    )

    # =========================================================================
    # 6. HEMBRAS - DE 2 O MÁS AÑOS (VACAS)
    # =========================================================================
    ventas_vacas_camal = models.IntegerField(
        null=True, blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(9999)],
        verbose_name='Número de cabezas vacas en Camal'
    )
    ventas_vacas_feria = models.IntegerField(
        null=True, blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(9999)],
        verbose_name='Número de cabezas vacas en Feria'
    )
    ventas_vacas_intermediario = models.IntegerField(
        null=True, blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(9999)],
        verbose_name='Número de cabezas vacas en Intermediario'
    )
    ventas_vacas = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(999)],
        verbose_name='Total de hembras vendidas de 2 o más años (Vacas)'
    )
    precio_venta_vacas = models.FloatField(
        null=True, blank=True,
        verbose_name='Precio de venta vacas'
    )
    peso_venta_vacas = models.FloatField(
        null=True, blank=True,
        verbose_name='Peso promedio de venta vacas'
    )
    unidad_medida_vacas = models.IntegerField(
        null=True, blank=True,
        verbose_name='Unidad de medida vacas (1: Libra / 2: Kilogramo)'
    )

    # =========================================================================
    # 7. TOTALES Y SUBTOTALES AGRUPADOS
    # =========================================================================
    subtotal_ventas_machos = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(999)],
        verbose_name='Subtotal de ventas machos'
    )
    subtotal_ventas_hembras = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(999)],
        verbose_name='Subtotal de ventas hembras'
    )
    total_machos_y_hembras_vendidos = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(999)],
        verbose_name='Total machos y hembras vendidos'
    )

    # =========================================================================
    # 8. CLASIFICACIÓN POR REGIÓN
    # =========================================================================
    sierra = models.CharField(max_length=20, null=True, blank=True, verbose_name='Sierra')
    costa = models.CharField(max_length=20, null=True, blank=True, verbose_name='Costa')
    amazonia = models.CharField(max_length=20, null=True, blank=True, verbose_name='Amazonía')
    zona_no_delimitada = models.CharField(max_length=20, null=True, blank=True, verbose_name='Zona no Delimitada')
    total_nacional = models.CharField(max_length=8, null=True, blank=True, verbose_name='Total Nacional')

    # =========================================================================
    # 9. VARIABLE ESTADÍSTICA
    # =========================================================================
    factor_de_expansion = models.FloatField(null=True, blank=True, verbose_name='Factor de expansión')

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