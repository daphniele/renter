from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from cloudinary.models import CloudinaryField

from imoveis.models import Imovel


class ContratoLocacao(models.Model):

    class StatusContrato(models.TextChoices):
        RASCUNHO = 'RASCUNHO', 'Rascunho'
        ALTERACOES_SOLICITADAS = 'ALTERACOES_SOLICITADAS', 'Alterações solicitadas'
        PENDENTE_ASSINATURA = 'PENDENTE_ASSINATURA', 'Pendente de assinatura'
        APROVADO_LOCATARIO = 'APROVADO_LOCATARIO', 'Aprovado pelo locatário'
        ATIVO = 'ATIVO', 'Ativo'
        ENCERRADO = 'ENCERRADO', 'Encerrado'
        CANCELADO = 'CANCELADO', 'Cancelado'

    class TipoGarantia(models.TextChoices):
        SEM_GARANTIA = 'SEM_GARANTIA', 'Sem garantia'
        FIADOR = 'FIADOR', 'Fiador'
        CAUCAO = 'CAUCAO', 'Caução'
        SEGURO_FIANCA = 'SEGURO_FIANCA', 'Seguro fiança'

    class IndiceReajuste(models.TextChoices):
        IPCA = 'IPCA', 'IPCA'
        IGPM = 'IGPM', 'IGP-M'
        FIXO = 'FIXO', 'Fixo'

    # relacionamentos com imóveis e usuários

    imovel = models.ForeignKey(
        Imovel,
        on_delete=models.PROTECT,
        related_name='contratos',
        verbose_name='imovel',
    )

    proprietario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='contratos_como_proprietario',
        verbose_name='proprietario',
    )

    locatario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='contratos_como_locatario',
        verbose_name='locatario',
    )

   # id do contrato

    numero_contrato = models.CharField(
        'numero do contrato',
        max_length=50,
        unique=True,
    )

    status = models.CharField(
        'status',
        max_length=30,
        choices=StatusContrato.choices,
        default=StatusContrato.RASCUNHO,
    )

    # snapshots

    proprietario_nome_snapshot = models.CharField(
        'nome do proprietario',
        max_length=255,
    )

    proprietario_email_snapshot = models.EmailField(
        'email do proprietario',
    )

    locatario_nome_snapshot = models.CharField(
        'nome do locatario',
        max_length=255,
    )

    locatario_email_snapshot = models.EmailField(
        'email do locatario',
    )

    endereco_imovel_snapshot = models.CharField(
        'endereco do imovel',
        max_length=255,
    )

    titulo_imovel_snapshot = models.CharField(
        'titulo do imovel',
        max_length=255,
    )

    # datas

    data_inicio = models.DateField(
        'data de inicio',
    )

    data_fim = models.DateField(
        'data de fim',
    )

    assinado_em = models.DateTimeField(
        'assinado em',
        blank=True,
        null=True,
    )

    encerrado_em = models.DateTimeField(
        'encerrado em',
        blank=True,
        null=True,
    )

    termino_solicitado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='terminos_de_contrato_solicitados',
        verbose_name='termino solicitado por',
        blank=True,
        null=True,
    )

    termino_solicitado_em = models.DateTimeField(
        'termino solicitado em',
        blank=True,
        null=True,
    )

    termino_aprovado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='terminos_de_contrato_aprovados',
        verbose_name='termino aprovado por',
        blank=True,
        null=True,
    )

    termino_aprovado_em = models.DateTimeField(
        'termino aprovado em',
        blank=True,
        null=True,
    )

    # valores (não retirados dos dados imóvel porque podem ser negociados)

    valor_aluguel = models.DecimalField(
        'valor do aluguel',
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
    )

    valor_condominio = models.DecimalField(
        'valor do condominio',
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        validators=[MinValueValidator(0)],
    )

    valor_iptu = models.DecimalField(
        'valor do iptu',
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        validators=[MinValueValidator(0)],
    )

    valor_caucao = models.DecimalField(
        'valor da caucao',
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        validators=[MinValueValidator(0)],
    )

    # dados de pagamento

    dia_vencimento = models.PositiveSmallIntegerField(
        'dia de vencimento',
    )

    multa_atraso_percentual = models.DecimalField(
        'multa por atraso (%)',
        max_digits=5,
        decimal_places=2,
        default=2,
    )

    juros_dia_percentual = models.DecimalField(
        'juros ao dia (%)',
        max_digits=5,
        decimal_places=3,
        default=0.033,
    )

    # garantia

    tipo_garantia = models.CharField(
        'tipo de garantia',
        max_length=30,
        choices=TipoGarantia.choices,
        default=TipoGarantia.SEM_GARANTIA,
    )

    # reajuste

    indice_reajuste = models.CharField(
        'indice de reajuste',
        max_length=20,
        choices=IndiceReajuste.choices,
        default=IndiceReajuste.IPCA,
    )

    frequencia_reajuste_meses = models.PositiveSmallIntegerField(
        'frequencia de reajuste em meses',
        default=12,
    )

   # pdf do contrato

    contrato_pdf = CloudinaryField(
        'contrato pdf',
        resource_type='raw',
        folder='renter/contratos',
        blank=True,
        null=True,
    )

    contrato_assinado_pdf = CloudinaryField(
        'contrato assinado pdf',
        resource_type='raw',
        folder='renter/contratos_assinados',
        blank=True,
        null=True,
    )

    hash_sha256 = models.CharField(
        'hash sha256',
        max_length=64,
        blank=True,
    )

    # integração gov.br para assinatura digital

    govbr_protocolo = models.CharField(
        'protocolo gov.br',
        max_length=255,
        blank=True,
    )

    govbr_id_assinatura = models.CharField(
        'id da assinatura gov.br',
        max_length=255,
        blank=True,
    )

    govbr_resposta = models.JSONField(
        'resposta gov.br',
        blank=True,
        null=True,
    )

    # campo de observações

    observacoes = models.TextField(
        'observacoes',
        blank=True,
    )

    # metadados

    criado_em = models.DateTimeField(
        auto_now_add=True,
    )

    atualizado_em = models.DateTimeField(
        auto_now=True,    )

  

    class Meta:
        verbose_name = 'contrato de locação'
        verbose_name_plural = 'contratos de locação'
        ordering = ['-criado_em']
    

    def __str__(self):
        return f'{self.numero_contrato} - {self.imovel}'
