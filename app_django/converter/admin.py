from django.contrib import admin
from django.contrib.admin import register
from .models import *

# Register your models here.
@register(Log)
class LogAdmin(admin.ModelAdmin):
    list_display = ['fecha','tipo','mensaje']