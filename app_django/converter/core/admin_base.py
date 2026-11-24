from django.contrib import admin
from ..campos_modelo import campos_filtro_listado, tiene_provincia_identificador

class ReadOnlyModelAdmin(admin.ModelAdmin):
    change_list_template = "admin/custom_change_list.html"

    def changelist_view(self, request, extra_context=None):
        campos = campos_filtro_listado(self.model, self.get_list_display(request))
        modelos = {self.model._meta.model_name: {"filtrar": True, "atributos": campos}}
        return super().changelist_view(request, {**(extra_context or {}), "modelos": modelos})

    def get_list_display(self, request):
        columnas = list(super().get_list_display(request))
        if tiene_provincia_identificador(self.model) and "provincia" not in columnas:
            posicion = columnas.index("identificador") + 1 if "identificador" in columnas else 0
            columnas.insert(posicion, "provincia")
        return columnas

    def get_queryset(self, request):
        queryset = super().get_queryset(request)
        if tiene_provincia_identificador(self.model):
            queryset = queryset.select_related("identificador")
        return queryset

    @admin.display(description="Provincia", ordering="identificador__provincia")
    def provincia(self, obj):
        return obj.identificador.get_provincia_display()
    
    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    # def has_delete_permission(self, request, obj=None):
    #     return False
