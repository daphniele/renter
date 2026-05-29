from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('imoveis', '0005_auto_20260524_2300'),
    ]

    operations = [
        migrations.AddField(
            model_name='imovel',
            name='status',
            field=models.CharField(
                choices=[
                    ('DISPONIVEL', 'Disponivel'),
                    ('LOCADO', 'Locado'),
                ],
                default='DISPONIVEL',
                max_length=20,
                verbose_name='status',
            ),
        ),
    ]
