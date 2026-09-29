from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _
from django.contrib import admin

SECTION_SKIPS = [
    # App labels
    'auth',
    # Models
    'log', 'watchfolder'
]

def custom_navigation(request):
    # --- PARTE 1: SECCIÓN ESTÁTICA ---
    # Aquí pones a mano lo que no cambia (con su permiso para superusuarios si quieres)
    navigation = []
    
    navigation.append({
        "title": _("Acciones Rápidas"),
        "separator": True,  # Top border
        "collapsible": False,  # Collapsible group of links
        "items": [
            {
                "title": _("Home"),
                "icon": "home",
                "link": reverse_lazy("admin:index")
            },
            {
                "title": _("Subir CSV"),
                "icon": "upload_file",
                "link": reverse_lazy("converter:subir_csv")
            }
        ],
    })

    if request.user.is_superuser:
        navigation.append({
            "title": _("Herramientas Avanzadas"),
            "separator": True,
            "collapsible": False,
            "items": [
                # {
                #     "title": _("Watchfolders"),
                #     "icon": "folder_eye",
                #     "link": reverse_lazy("admin:converter_watchfolder_changelist")
                # },
                {
                    "title": _("Logs"),
                    "icon": "list_alt",
                    "link": reverse_lazy("admin:converter_log_changelist")
                },
            ]
        })
        
    model_items = []
    for model, model_admin in admin.site._registry.items():
        app_label = model._meta.app_label
        model_name = model._meta.model_name
        
        # Ignoramos modelos genéricos
        if app_label in SECTION_SKIPS or model_name in SECTION_SKIPS:
            continue

        model_items.append({
            "title": model._meta.verbose_name_plural.capitalize(),
            "icon": "data_table", # Icono genérico para todos
            "link": reverse_lazy(f"admin:{app_label}_{model_name}_changelist"),
        })

    # Si encontró modelos en tu app, creamos el apartado y los metemos dentro
    if model_items:
        navigation.append({
            "title": _("Mis Modelos"),
            "separator": True,
            "items": model_items,
        })

    return navigation