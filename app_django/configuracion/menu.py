from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _
from django.contrib import admin
from django.utils.html import format_html
from converter.models import *

SECTION_SKIPS = [
    # App labels
    "auth",
    # Models
    "log", "watchfolder", "parametro", "identificador","diccionarios"
]

def custom_navigation(request):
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
            },
            {
                "title": _("Comparar"),
                "icon": "compare_arrows",
                "link": reverse_lazy("converter:API_multitablas")
            }
        ],
    })

    hay_claves_faltantes = any(
        Diccionarios.objects.values_list("claves_faltantes", flat=True)
    )

    if request.user.is_superuser:
        navigation.append({
            "title": _("Herramientas Avanzadas"),
            "separator": True,
            "collapsible": False,
            "items": [
                {
                    "title": _("Watchfolders"),
                    "icon": "folder_eye",
                    "link": reverse_lazy("admin:converter_watchfolder_changelist")
                },
                {
                    "title": _("Logs"),
                    "icon": "list_alt",
                    "link": reverse_lazy("admin:converter_log_changelist")
                },
                {
                    "title": _("Identificadores"),
                    "icon": "fingerprint",
                    "link": reverse_lazy("admin:converter_identificador_changelist")
                },
                {
                    "title": (
                        format_html(
                            '<span class="diccionario-pendiente">{}</span>',
                            _("Diccionarios"),
                        )
                        if hay_claves_faltantes
                        else _("Diccionarios")
                    ),
                    "icon": "dictionary",
                    "link": reverse_lazy("admin:converter_diccionarios_changelist"),
                }
            ]
        })
        
    model_items, celery_beat = [], []
    for model, model_admin in admin.site._registry.items():
        app_label = model._meta.app_label
        model_name = model._meta.model_name
        
        # Saltarme el auth, logs y watchfolders
        if app_label == 'converter' and model_name not in SECTION_SKIPS:
            model_items.append({
                "title": model._meta.verbose_name_plural.capitalize(),
                "icon": "data_table", # Icono genérico para todos
                "link": reverse_lazy(f"admin:{app_label}_{model_name}_changelist"),
            })
        elif app_label not in SECTION_SKIPS and model_name not in SECTION_SKIPS:
            celery_beat.append({
                "title": model._meta.verbose_name_plural.capitalize(),
                "icon": "timer",
                "link": reverse_lazy(f"admin:{app_label}_{model_name}_changelist"),
            })
    
    navigation.append({
        "title": _("Modelos de CSV"),
        "separator": True,
        "items": model_items,
    })
    if request.user.is_superuser:
        navigation.append({
            "title": _("Programación de Intervalo"),
            "separator": True,
            "items": celery_beat,
        })

    return navigation