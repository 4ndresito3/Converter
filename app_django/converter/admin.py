from unfold import admin
from django.contrib.admin import register, site
from .models import *
from .core.admin_overrides import *
from .core.admin_base import ReadOnlyModelAdmin

@register(Log)
class LogAdmin(ReadOnlyModelAdmin):
    list_display = ['fecha','tipo','mensaje']

@register(WatchFolder)
class WatchFolderAdmin(admin.ModelAdmin):
    list_display = [atrib.name for atrib in WatchFolder._meta.fields]

@register(Diccionarios)
class DiccionariosAdmin(admin.ModelAdmin):
    list_display = [atrib.name for atrib in Diccionarios._meta.fields]
    change_list_template = "admin/dict_change_list.html"
    readonly_fields = ("modelo", "campos")

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

@register(Identificador)
class IdentificadorAdmin(ReadOnlyModelAdmin):
    list_display = [atrib.name for atrib in Identificador._meta.fields]
    def get_model_perms(self, request):
        if not request.user.is_superuser:
            return {}
        return super().get_model_perms(request)

@register(Parametro)
class ParametroAdmin(admin.ModelAdmin):
    list_display = [atrib.name for atrib in Parametro._meta.fields] #+ [atrib.name for atrib in FiltroParametro._meta.fields]
    class Media:
        js = ("js/modelo_parametro.js",)

@register(ArbolDisperso)
class ArbolDispersoAdmin(ReadOnlyModelAdmin):
    list_display = [atrib.name for atrib in ArbolDisperso._meta.fields]

@register(AveCampo)
class AveCampoAdmin(ReadOnlyModelAdmin):
    list_display = [atrib.name for atrib in AveCampo._meta.fields]

@register(AvePlantel)
class AvePlantelAdmin(ReadOnlyModelAdmin):
    list_display = [atrib.name for atrib in AvePlantel._meta.fields]

@register(CaracteristicaGeneral)
class CaracteristicaGeneralAdmin(ReadOnlyModelAdmin):
    list_display = [atrib.name for atrib in CaracteristicaGeneral._meta.fields]

@register(CultivoPermanente)
class CultivoPermanenteAdmin(ReadOnlyModelAdmin):
    list_display = [atrib.name for atrib in CultivoPermanente._meta.fields]

@register(CultivoTransitorio)
class CultivoTransitorioAdmin(ReadOnlyModelAdmin):
    list_display = [atrib.name for atrib in CultivoTransitorio._meta.fields]

@register(Empleo)
class EmpleoAdmin(ReadOnlyModelAdmin):
    list_display = [atrib.name for atrib in Empleo._meta.fields]

@register(FlorPermanente)
class FlorPermanenteAdmin(ReadOnlyModelAdmin):
    list_display = [atrib.name for atrib in FlorPermanente._meta.fields]

@register(FlorTransitoria)
class FlorTransitoriaAdmin(ReadOnlyModelAdmin):
    list_display = [atrib.name for atrib in FlorTransitoria._meta.fields]

@register(GanadoOvino)
class GanadoOvinoAdmin(ReadOnlyModelAdmin):
    list_display = [atrib.name for atrib in GanadoOvino._meta.fields]

@register(GanadoPorcino)
class GanadoPorcinoAdmin(ReadOnlyModelAdmin):
    list_display = [atrib.name for atrib in GanadoPorcino._meta.fields]

@register(GanadoVacuno)
class GanadoVacunoAdmin(ReadOnlyModelAdmin):
    list_display = [atrib.name for atrib in GanadoVacuno._meta.fields]

@register(MovimientoGanado)
class MovimientoGanadoAdmin(ReadOnlyModelAdmin):
    list_display = [atrib.name for atrib in MovimientoGanado._meta.fields]

@register(OtraEspecie)
class OtraEspecieAdmin(ReadOnlyModelAdmin):
    list_display = [atrib.name for atrib in OtraEspecie._meta.fields]

@register(PastoCultivado)
class PastoCultivadoAdmin(ReadOnlyModelAdmin):
    list_display = [atrib.name for atrib in PastoCultivado._meta.fields]

@register(UsoSuelo)
class UsoSueloAdmin(ReadOnlyModelAdmin):
    list_display = [atrib.name for atrib in UsoSuelo._meta.fields]
    
@register(VentaGanadoOvino)
class VentaGanadoOvinoAdmin(ReadOnlyModelAdmin):
    list_display = [atrib.name for atrib in VentaGanadoOvino._meta.fields]

@register(VentaGanadoPorcino)
class VentaGanadoPorcinoAdmin(ReadOnlyModelAdmin):
    list_display = [atrib.name for atrib in VentaGanadoPorcino._meta.fields]

@register(VentaGanadoVacuno)
class VentaGanadoVacunoAdmin(ReadOnlyModelAdmin):
    list_display = [atrib.name for atrib in VentaGanadoVacuno._meta.fields]
