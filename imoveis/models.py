from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models


class Imovel(models.Model):
    class TipoImovel(models.TextChoices):
        APARTAMENTO = 'APARTAMENTO', 'Apartamento'
        CASA = 'CASA', 'Casa'
        KITNET = 'KITNET', 'Kitnet'
        QUARTO = 'QUARTO', 'Quarto'
        LOFT = 'LOFT', 'Loft'
        STUDIO = 'STUDIO', 'Studio'
        SOBRADO = 'SOBRADO', 'Sobrado'

    class Bairro(models.TextChoices):
        CENTRO = 'CENTRO', 'Centro'
        SANTA_MARIA = 'SANTA_MARIA', 'Santa Maria'
        EFAPI = 'EFAPI', 'Efapi'
        BELA_VISTA = 'BELA_VISTA', 'Bela Vista'
        JARDIM_ITALIA = 'JARDIM_ITALIA', 'Jardim Italia'
        PASSO_DOS_FORTES = 'PASSO_DOS_FORTES', 'Passo dos Fortes'
        MARIA_GORETTI = 'MARIA_GORETTI', 'Maria Goretti'

    proprietario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='imoveis',
        verbose_name='proprietario',
    )
    titulo = models.CharField('titulo', max_length=255)
    descricao = models.TextField('descricao')
    tipo_imovel = models.CharField('tipo de imovel', max_length=20, choices=TipoImovel.choices)
    aluguel_mensal = models.DecimalField(
        'aluguel mensal',
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
    )
    condominio = models.DecimalField(
        'condominio',
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        validators=[MinValueValidator(0)],
    )
    iptu = models.DecimalField(
        'iptu',
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        validators=[MinValueValidator(0)],
    )
    area_m2 = models.PositiveIntegerField('area em m2')
    quartos = models.PositiveSmallIntegerField('quartos')
    suites = models.PositiveSmallIntegerField('suites', blank=True, null=True)
    banheiros = models.PositiveSmallIntegerField('banheiros')
    vagas = models.PositiveSmallIntegerField('vagas', blank=True, null=True)
    wifi = models.BooleanField(default=False)
    academia = models.BooleanField(default=False)
    piscina = models.BooleanField(default=False)
    pet_friendly = models.BooleanField(default=False)
    ar_condicionado = models.BooleanField(default=False)
    mobiliado = models.BooleanField(default=False)
    churrasqueira = models.BooleanField(default=False)
    varanda = models.BooleanField(default=False)
    endereco_completo = models.CharField('endereco completo', max_length=255)
    bairro = models.CharField(max_length=30, choices=Bairro.choices)
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'imovel'
        verbose_name_plural = 'imoveis'
        ordering = ['-criado_em']

    def __str__(self):
        return self.titulo
