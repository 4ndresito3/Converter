from django.db import models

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
    codigo = models.CharField(max_length=2, unique=True, primary_key = True)
    descripcion = models.CharField(max_length=255, blank = True)

class Segmento(models.Model):
    codigo = models.CharField(max_length = 5, unique = True, primary_key = True)
    estrato = models.ForeignKey(Estrato, on_delete = models.DO_NOTHING)

### Municipio
class Canton(models.Model):
    codigo = models.CharField(max_length = 2, primary_key = True)
    provincia = models.CharField(choices = Provincias.choices)
    nombre = models.CharField(max_length = 50)

### Barrio/Distrito/Pedanía
class Parroquia(models.Model):
    codigo = models.CharField(max_length = 2, primary_key = True)
    canton = models.ForeignKey(Canton)
    nombre = models.CharField(max_length = 100)
    # tipo URBANA | RURAL

class Identificador(models.Model):
    codigo = models.CharField(max_length = 17, unique = True, primary_key = True)
    provincia = models.CharField(max_length = 2, choices = Provincias.choices)
    canton = models.ForeignKey(Canton)
    parroquia = models.ForeignKey(Parroquia)
    estrato = models.ForeignKey(Estrato, on_delete = models.DO_NOTHING)
    segmento = models.ForeignKey(Segmento, on_delete = models.DO_NOTHING)
    n_cuestionario = models.CharField(max_length=4)

# Create your models here.
class ArbolDisperso(models.Model):
    identificador = models.ForeignKey(Identificador, null = False,  on_delete = models.DO_NOTHING, related_name = 'arboles_dispersos')
    