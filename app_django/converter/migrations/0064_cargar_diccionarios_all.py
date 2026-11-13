from converter.functions import cargar_diccionarios
import django.db.models.fields
import functools
from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [
        ('converter', '0063_diccionarios'),
    ]

    operations = [
        migrations.RunPython(cargar_diccionarios),
    ]