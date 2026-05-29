from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('contratos', '0001_initial'),
    ]

    operations = [
        migrations.AlterField(
            model_name='contratolocacao',
            name='status',
            field=models.CharField(
                choices=[
                    ('RASCUNHO', 'Rascunho'),
                    ('ALTERACOES_SOLICITADAS', 'Alteracoes solicitadas'),
                    ('PENDENTE_ASSINATURA', 'Pendente de assinatura'),
                    ('APROVADO_LOCATARIO', 'Aprovado pelo locatario'),
                    ('ATIVO', 'Ativo'),
                    ('ENCERRADO', 'Encerrado'),
                    ('CANCELADO', 'Cancelado'),
                ],
                default='RASCUNHO',
                max_length=30,
                verbose_name='status',
            ),
        ),
    ]
