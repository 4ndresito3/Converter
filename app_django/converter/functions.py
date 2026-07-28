from .models import *

# FUNCTIONS GO HERE #
def loggear(tipo, mensaje):
    Log.objects.create(tipo=tipo, mensaje=mensaje)