from .models import *
from django.apps import apps

# FUNCTIONS GO HERE #
def loggear(tipo, mensaje):
    Log.objects.create(tipo=tipo, mensaje=mensaje)

def csv_detection(file_name):
    normalized_type = file_name.split("_")
    type = normalized_type[1][:-3].upper()
    year = int(normalized_type[-1].removesuffix(".csv"))
    for model in apps.get_app_config('converter').get_models():
        model_type = "".join(filter(str.isupper,model.__name__))
        
        if type == "CT" and model.__name__ == "CultivoTransitorio":
            return model,year
        if type == "EU" and model.__name__ == "Empleo":
            return model,year
        if type == "GV" and model.__name__ == "GanadoOvino":
            return model,year
        if type == "GL" and model.__name__ == "GanadoVacuno":
            return model,year
        if type == "VM" and model.__name__ == "MovimientoGanado":
            return model,year
        if type == "SU" and model.__name__ == "UsoSuelo":
            return model, year
        if type == "VGL" and model.__name__ == "VentaGanadoVacuno":
            return model, year
        if type == model_type and model.__name__ != "Empleo" and model.__name__ != "GanadoOvino":
            return model,year
    