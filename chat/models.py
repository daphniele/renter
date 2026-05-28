# ainda estamos estudando essa funcionalidade também
# o chat não permitirá alteração do texto após o envio nem exclusão, para garantir a integridade do diálogo 

from django.conf import settings
from django.db import models
from cloudinary.models import CloudinaryField


class Conversa(models.Model):

    class StatusConversa(models.TextChoices):
        ATIVA = 'ATIVA', 'Ativa'
        ENCERRADA = 'ENCERRADA', 'Encerrada'
        BLOQUEADA = 'BLOQUEADA', 'Bloqueada'

    imovel = models.ForeignKey(
        'imoveis.Imovel',
        on_delete=models.CASCADE,
        related_name='conversas',
        verbose_name='imovel',
    )

    proprietario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='conversas_como_proprietario',
        verbose_name='proprietario',
    )

    locatario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='conversas_como_locatario',
        verbose_name='locatario',
    )

    status = models.CharField(
        'status',
        max_length=20,
        choices=StatusConversa.choices,
        default=StatusConversa.ATIVA,
    )

    ultima_mensagem_em = models.DateTimeField(
        'ultima mensagem em',
        blank=True,
        null=True,
    )

    criada_em = models.DateTimeField(
        auto_now_add=True,
    )

    atualizada_em = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        verbose_name = 'conversa'
        verbose_name_plural = 'conversas'
        ordering = ['-ultima_mensagem_em', '-criada_em']

        unique_together = ('imovel', 'proprietario', 'locatario')

        indexes = [
            models.Index(fields=['ultima_mensagem_em']),
        ]

    def __str__(self):
        return f'{self.locatario} ↔ {self.proprietario}'


# mensagens

class Mensagem(models.Model):

    class TipoMensagem(models.TextChoices):
        TEXTO = 'TEXTO', 'Texto'
        IMAGEM = 'IMAGEM', 'Imagem'
        ARQUIVO = 'ARQUIVO', 'Arquivo'
        SISTEMA = 'SISTEMA', 'Sistema'

    conversa = models.ForeignKey(
        Conversa,
        on_delete=models.CASCADE,
        related_name='mensagens',
        verbose_name='conversa',
    )

    remetente = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='mensagens_enviadas',
        verbose_name='remetente',
    )

    tipo = models.CharField(
        'tipo',
        max_length=20,
        choices=TipoMensagem.choices,
        default=TipoMensagem.TEXTO,
    )

    texto = models.TextField(
        'texto',
        blank=True,
    )

    resposta_para = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        related_name='respostas',
        blank=True,
        null=True,
        verbose_name='resposta para',
    )

    criada_em = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        verbose_name = 'mensagem'
        verbose_name_plural = 'mensagens'
        ordering = ['criada_em']

        indexes = [
            models.Index(fields=['conversa', 'criada_em']),
            models.Index(fields=['remetente']),
        ]

    def __str__(self):
        return f'Mensagem de {self.remetente}'


# arquivos

class MensagemArquivo(models.Model):

    mensagem = models.ForeignKey(
        Mensagem,
        on_delete=models.CASCADE,
        related_name='arquivos',
        verbose_name='mensagem',
    )

    arquivo = CloudinaryField(
        'arquivo',
        resource_type='auto',
        folder='renter/chat',
    )

    nome_original = models.CharField(
        'nome original',
        max_length=255,
    )

    tamanho_bytes = models.BigIntegerField(
        'tamanho em bytes',
        blank=True,
        null=True,
    )

    mime_type = models.CharField(
        'mime type',
        max_length=100,
        blank=True,
    )

    criado_em = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        verbose_name = 'arquivo da mensagem'
        verbose_name_plural = 'arquivos da mensagem'

    def __str__(self):
        return self.nome_original


# leitura das mensagens

class MensagemLeitura(models.Model):

    mensagem = models.ForeignKey(
        Mensagem,
        on_delete=models.CASCADE,
        related_name='leituras',
        verbose_name='mensagem',
    )

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='leituras_de_mensagens',
        verbose_name='usuario',
    )

    lida_em = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        verbose_name = 'leitura de mensagem'
        verbose_name_plural = 'leituras de mensagens'

        unique_together = ('mensagem', 'usuario')

        indexes = [
            models.Index(fields=['usuario']),
        ]

    def __str__(self):
        return f'{self.usuario} leu mensagem {self.mensagem_id}'