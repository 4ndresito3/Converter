from .models import *
from django.apps import apps

# FUNCTIONS GO HERE #
def loggear(tipo, mensaje):
    Log.objects.create(tipo=tipo, mensaje=mensaje)

def csv_detection(file_name):
    normalized_type = file_name.split("_")
    type = normalized_type[1][:-3].upper()
    year = normalized_type[3].removesuffix(".csv")
    for model in apps.get_models():
        model_type = "".join(filter(str.isupper,model.__name__))
        if type == model_type:
            return model,year
    