from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("converter", "0068_alter_ganadoovino_options_and_more"),
    ]

    operations = [
        migrations.AlterField(
            model_name="cultivopermanente",
            name="nueva_clave_de_cultivo",
            field=models.CharField(default="-1", max_length=255),
        ),
        migrations.AlterField(
            model_name="cultivotransitorio",
            name="nueva_clave_de_cultivo",
            field=models.CharField(default="-1", max_length=255),
        ),
        migrations.AlterField(
            model_name="pastocultivado",
            name="nueva_clave_de_cultivo",
            field=models.CharField(default="-1", max_length=255),
        ),
    ]
