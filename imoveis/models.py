from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
# from cloudinary.models import CloudinaryField
from django.db import models


class Imovel(models.Model):
    class StatusImovel(models.TextChoices):
        DISPONIVEL = 'DISPONIVEL', 'Disponível'
        LOCADO = 'LOCADO', 'Locado'
        INDISPONIVEL = 'INDISPONIVEL', 'Indisponível'

    class TipoImovel(models.TextChoices):
        APARTAMENTO = 'APARTAMENTO', 'Apartamento'
        CASA = 'CASA', 'Casa'
        KITNET = 'KITNET', 'Kitnet'
        QUARTO = 'QUARTO', 'Quarto'
        LOFT = 'LOFT', 'Loft'
        STUDIO = 'STUDIO', 'Studio'
        SOBRADO = 'SOBRADO', 'Sobrado'
        SALA_COMERCIAL = 'SALA COMERCIAL', 'Sala comercial'

    class Bairro(models.TextChoices):
        AGUA_SANTA = 'AGUA_SANTA', 'Água Santa'
        ALVORADA = 'ALVORADA', 'Alvorada'
        ALTO_DA_SERRA = 'ALTO_DA_SERRA', 'Alto da Serra'
        ARARAS = 'ARARAS', 'Araras'
        AUTODROMO = 'AUTODROMO', 'Autódromo'
        BELA_VISTA = 'BELA_VISTA', 'Bela Vista'
        BELVEDERE = 'BELVEDERE', 'Belvedere'
        BOA_VISTA = 'BOA_VISTA', 'Boa Vista'
        BOM_PASTOR = 'BOM_PASTOR', 'Bom Pastor'
        BOM_RETIRO = 'BOM_RETIRO', 'Bom Retiro'
        CAMPESINO = 'CAMPESINO', 'Campesino'
        CENTRO = 'CENTRO', 'Centro'
        CRISTO_REI = 'CRISTO_REI', 'Cristo Rei'
        DESBRAVADOR = 'DESBRAVADOR', 'Desbravador'
        DOM_GERONIMO = 'DOM_GERONIMO', 'Dom Gerônimo'
        DOM_PASCOAL = 'DOM_PASCOAL', 'Dom Pascoal'
        ELDORADO = 'ELDORADO', 'Eldorado'
        ENGENHO_BRAUN = 'ENGENHO_BRAUN', 'Engenho Braun'
        EFAPI = 'EFAPI', 'Efapi'
        ESPLANADA = 'ESPLANADA', 'Esplanada'
        FIGUEIRA = 'FIGUEIRA', 'Figueira'
        FRONTEIRA_SUL = 'FRONTEIRA_SUL', 'Fronteira Sul'
        GOIO_EN = 'GOIO_EN', 'Goio-ên'
        INDUSTRIAL = 'INDUSTRIAL', 'Industrial'
        INTERIOR = 'INTERIOR', 'Interior'
        JARDIM_AMERICA = 'JARDIM_AMERICA', 'Jardim América'
        JARDIM_EUROPA = 'JARDIM_EUROPA', 'Jardim Europa'
        JARDIM_ITALIA = 'JARDIM_ITALIA', 'Jardim Itália'
        LAJEADO = 'LAJEADO', 'Lajeado'
        LIDER = 'LIDER', 'Líder'
        MARECHAL_BORMANN = 'MARECHAL_BORMANN', 'Marechal Bormann'
        MARIA_GORETTI = 'MARIA_GORETTI', 'Maria Goretti'
        MONTE_BELO = 'MONTE_BELO', 'Monte Belo'
        PALMITAL = 'PALMITAL', 'Palmital'
        PARAISO = 'PARAISO', 'Paraíso'
        PARQUE_DAS_PALMEIRAS = 'PARQUE_DAS_PALMEIRAS', 'Parque das Palmeiras'
        PASSO_DOS_FORTES = 'PASSO_DOS_FORTES', 'Passo dos Fortes'
        PINHEIRINHO = 'PINHEIRINHO', 'Pinheirinho'
        PRESIDENTE_MEDICI = 'PRESIDENTE_MEDICI', 'Presidente Médici'
        PROGRESSO = 'PROGRESSO', 'Progresso'
        QUEDAS_DO_PALMITAL = 'QUEDAS_DO_PALMITAL', 'Quedas do Palmital'
        SAIC = 'SAIC', 'Saic'
        SANTA_MARIA = 'SANTA_MARIA', 'Santa Maria'
        SANTA_PAULINA = 'SANTA_PAULINA', 'Santa Paulina'
        SANTO_ANTONIO = 'SANTO_ANTONIO', 'Santo Antônio'
        SANTOS_DUMONT = 'SANTOS_DUMONT', 'Santos Dumont'
        SAO_CRISTOVAO = 'SAO_CRISTOVAO', 'São Cristóvão'
        SAO_LUCAS = 'SAO_LUCAS', 'São Lucas'
        SAO_PEDRO = 'SAO_PEDRO', 'São Pedro'
        SEMINARIO = 'SEMINARIO', 'Seminário'
        TREVO = 'TREVO', 'Trevo'
        UNIVERSITARIO = 'UNIVERSITARIO', 'Universitário'
        VILA_REAL = 'VILA_REAL', 'Vila Real'
        VILA_RICA = 'VILA_RICA', 'Vila Rica'


    proprietario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='imoveis',
        verbose_name='proprietario',
    )
    status = models.CharField(
        'status',
        max_length=20,
        choices=StatusImovel.choices,
        default=StatusImovel.DISPONIVEL,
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
    # documento_propriedade = CloudinaryField(
    #     'documento de propriedade',
    #     resource_type='raw',
    #     folder='renter/documentos',
    #     blank=True,
    #     null=True,
    # )

    documento_propriedade = models.FileField(
        'documento de propriedade',
        upload_to='documentos/',
        blank=True,
        null=True,
    )
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'imovel'
        verbose_name_plural = 'imoveis'
        ordering = ['-criado_em']

    def __str__(self):
        return self.titulo

    @property
    def foto_capa(self):
        fotos_em_cache = getattr(self, '_prefetched_objects_cache', {}).get('fotos')
        if fotos_em_cache is not None:
            fotos_ordenadas = sorted(fotos_em_cache, key=lambda foto: (foto.ordem, foto.id))
            return fotos_ordenadas[0] if fotos_ordenadas else None
        return self.fotos.order_by('ordem', 'id').first()

    @property
    def foto_capa_url(self):
        foto = self.foto_capa
        if foto and foto.imagem:
            return foto.imagem.url
        return ''


class ImovelFoto(models.Model):
    imovel = models.ForeignKey(
        Imovel,
        on_delete=models.CASCADE,
        related_name='fotos',
        verbose_name='imovel',
    )
    # imagem = CloudinaryField('imagem', resource_type='image', folder='renter/imoveis')
    imagem = models.ImageField('imagem',upload_to='imoveis/',)
    ordem = models.PositiveSmallIntegerField(default=0)
    criada_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'foto do imovel'
        verbose_name_plural = 'fotos do imovel'
        ordering = ['ordem', 'id']

    def __str__(self):
        return f'Foto de {self.imovel.titulo}'


class InteresseImovel(models.Model):
    imovel = models.ForeignKey(
        Imovel,
        on_delete=models.CASCADE,
        related_name='interesses',
        verbose_name='imovel',
    )
    locatario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='interesses_em_imoveis',
        verbose_name='locatario',
    )
    mensagem = models.TextField(blank=True)
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'interesse em imovel'
        verbose_name_plural = 'interesses em imoveis'
        ordering = ['-criado_em']
        unique_together = ('imovel', 'locatario')

    def __str__(self):
        return f'{self.locatario} interessado em {self.imovel}'
