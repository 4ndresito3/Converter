from unfold import admin
from django.contrib.admin import register, site
from .models import *

### Unfold's overwriting of users and groups
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.admin import GroupAdmin as BaseGroupAdmin
from django.contrib.auth.models import User, Group

site.unregister(User)
@register(User)
class UserAdmin(BaseUserAdmin, admin.ModelAdmin):
    from unfold.forms import AdminPasswordChangeForm, UserChangeForm, UserCreationForm
    form = UserChangeForm
    add_form = UserCreationForm
    change_password_form = AdminPasswordChangeForm

site.unregister(Group)
@register(Group)
class GroupAdmin(BaseGroupAdmin, admin.ModelAdmin):
    pass

### END Unfolds overwriting

@register(Log)
class LogAdmin(admin.ModelAdmin):
    list_display = ['fecha','tipo','mensaje']

@register(WatchFolder)
class WatchFolderAdmin(admin.ModelAdmin):
    list_display = [atrib.name for atrib in WatchFolder._meta.fields]

@register(ArbolDisperso)
class ArbolDispersoAdmin(admin.ModelAdmin):
    list_display = [atrib.name for atrib in ArbolDisperso._meta.fields]

@register(AveCampo)
class AveCampoAdmin(admin.ModelAdmin):
    list_display = [atrib.name for atrib in AveCampo._meta.fields]

@register(AvePlantel)
class AvePlantelAdmin(admin.ModelAdmin):
    list_display = [atrib.name for atrib in AvePlantel._meta.fields]

@register(CaracteristicaGeneral)
class CaracteristicaGeneralAdmin(admin.ModelAdmin):
    list_display = [atrib.name for atrib in CaracteristicaGeneral._meta.fields]

@register(CultivoPermanente)
class CultivoPermanenteAdmin(admin.ModelAdmin):
    list_display = [atrib.name for atrib in CultivoPermanente._meta.fields]

@register(CultivoTransitorio)
class CultivoTransitorioAdmin(admin.ModelAdmin):
    list_display = [atrib.name for atrib in CultivoTransitorio._meta.fields]

@register(Empleo)
class EmpleoAdmin(admin.ModelAdmin):
    list_display = [atrib.name for atrib in Empleo._meta.fields]

@register(FlorPermanente)
class FlorPermanenteAdmin(admin.ModelAdmin):
    list_display = [atrib.name for atrib in FlorPermanente._meta.fields]

@register(FlorTransitoria)
class FlorTransitoriaAdmin(admin.ModelAdmin):
    list_display = [atrib.name for atrib in FlorTransitoria._meta.fields]

@register(GanadoOvino)
class GanadoOvinoAdmin(admin.ModelAdmin):
    list_display = [atrib.name for atrib in GanadoOvino._meta.fields]

@register(GanadoPorcino)
class GanadoPorcinoAdmin(admin.ModelAdmin):
    list_display = [atrib.name for atrib in GanadoPorcino._meta.fields]

@register(GanadoVacuno)
class GanadoVacunoAdmin(admin.ModelAdmin):
    list_display = [atrib.name for atrib in GanadoVacuno._meta.fields]

@register(MovimientoGanado)
class MovimientoGanadoAdmin(admin.ModelAdmin):
    list_display = [atrib.name for atrib in MovimientoGanado._meta.fields]

@register(OtraEspecie)
class OtraEspecieAdmin(admin.ModelAdmin):
    list_display = [atrib.name for atrib in OtraEspecie._meta.fields]

@register(PastoCultivado)
class PastoCultivadoAdmin(admin.ModelAdmin):
    list_display = [atrib.name for atrib in PastoCultivado._meta.fields]

@register(UsoSuelo)
class UsoSueloAdmin(admin.ModelAdmin):
    list_display = [atrib.name for atrib in UsoSuelo._meta.fields]
    
@register(VentaGanadoOvino)
class VentaGanadoOvinoAdmin(admin.ModelAdmin):
    list_display = [atrib.name for atrib in VentaGanadoOvino._meta.fields]

@register(VentaGanadoPorcino)
class VentaGanadoPorcinoAdmin(admin.ModelAdmin):
    list_display = [atrib.name for atrib in VentaGanadoPorcino._meta.fields]

@register(VentaGanadoVacuno)
class VentaGanadoVacunoAdmin(admin.ModelAdmin):
    list_display = [atrib.name for atrib in VentaGanadoVacuno._meta.fields]
