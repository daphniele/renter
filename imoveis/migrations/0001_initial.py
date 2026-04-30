import django.core.validators
import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        ('usuarios', '0001_initial'),
    ]

    operations = [
        migrations.CreateModel(
            name='Imovel',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('titulo', models.CharField(max_length=255, verbose_name='titulo')),
                ('descricao', models.TextField(verbose_name='descricao')),
                ('tipo_imovel', models.CharField(choices=[('APARTAMENTO', 'Apartamento'), ('CASA', 'Casa'), ('KITNET', 'Kitnet'), ('QUARTO', 'Quarto'), ('LOFT', 'Loft'), ('STUDIO', 'Studio'), ('SOBRADO', 'Sobrado')], max_length=20, verbose_name='tipo de imovel')),
                ('aluguel_mensal', models.DecimalField(decimal_places=2, max_digits=10, validators=[django.core.validators.MinValueValidator(0)], verbose_name='aluguel mensal')),
                ('condominio', models.DecimalField(blank=True, decimal_places=2, max_digits=10, null=True, validators=[django.core.validators.MinValueValidator(0)], verbose_name='condominio')),
                ('iptu', models.DecimalField(blank=True, decimal_places=2, max_digits=10, null=True, validators=[django.core.validators.MinValueValidator(0)], verbose_name='iptu')),
                ('area_m2', models.PositiveIntegerField(verbose_name='area em m2')),
                ('quartos', models.PositiveSmallIntegerField(verbose_name='quartos')),
                ('suites', models.PositiveSmallIntegerField(blank=True, null=True, verbose_name='suites')),
                ('banheiros', models.PositiveSmallIntegerField(verbose_name='banheiros')),
                ('vagas', models.PositiveSmallIntegerField(blank=True, null=True, verbose_name='vagas')),
                ('wifi', models.BooleanField(default=False)),
                ('academia', models.BooleanField(default=False)),
                ('piscina', models.BooleanField(default=False)),
                ('pet_friendly', models.BooleanField(default=False)),
                ('ar_condicionado', models.BooleanField(default=False)),
                ('mobiliado', models.BooleanField(default=False)),
                ('churrasqueira', models.BooleanField(default=False)),
                ('varanda', models.BooleanField(default=False)),
                ('endereco_completo', models.CharField(max_length=255, verbose_name='endereco completo')),
                ('bairro', models.CharField(choices=[('CENTRO', 'Centro'), ('SANTA_MARIA', 'Santa Maria'), ('EFAPI', 'Efapi'), ('BELA_VISTA', 'Bela Vista'), ('JARDIM_ITALIA', 'Jardim Italia'), ('PASSO_DOS_FORTES', 'Passo dos Fortes'), ('MARIA_GORETTI', 'Maria Goretti')], max_length=30)),
                ('criado_em', models.DateTimeField(auto_now_add=True)),
                ('atualizado_em', models.DateTimeField(auto_now=True)),
                ('proprietario', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='imoveis', to='usuarios.usuario', verbose_name='proprietario')),
            ],
            options={
                'verbose_name': 'imovel',
                'verbose_name_plural': 'imoveis',
                'ordering': ['-criado_em'],
            },
        ),
    ]
