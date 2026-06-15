from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from usuarios.decorators import proprietario_required

from chat.models import Conversa, Mensagem

# from .cloudinary_utils import cloudinary_configurado
from .forms import ImovelForm
from .models import Imovel, ImovelFoto, InteresseImovel


TAMANHO_MAXIMO_IMAGEM = 10 * 1024 * 1024
TAMANHO_MAXIMO_DOCUMENTO = 10 * 1024 * 1024


def _validar_fotos(arquivos):
    erros = []
    for arquivo in arquivos:
        content_type = getattr(arquivo, 'content_type', '') or ''
        if not content_type.startswith('image/'):
            erros.append(f'O arquivo "{arquivo.name}" nao e uma imagem valida.')
        if getattr(arquivo, 'size', 0) > TAMANHO_MAXIMO_IMAGEM:
            erros.append(f'O arquivo "{arquivo.name}" excede o limite de 10 MB.')
    return erros


def _processar_fotos(imovel, arquivos):
    ordem_inicial = imovel.fotos.count()
    for indice, arquivo in enumerate(arquivos, start=ordem_inicial):
        ImovelFoto.objects.create(imovel=imovel, imagem=arquivo, ordem=indice)


def _remover_fotos(imovel, ids_para_remover):
    if ids_para_remover:
        imovel.fotos.filter(id__in=ids_para_remover).delete()


def _validar_documento(documento):
    if not documento:
        return []

    erros = []
    content_type = getattr(documento, 'content_type', '') or ''
    nome = documento.name.lower()

    if content_type not in {'application/pdf'} and not nome.endswith('.pdf'):
        erros.append('O documento de propriedade deve ser um arquivo PDF.')

    if getattr(documento, 'size', 0) > TAMANHO_MAXIMO_DOCUMENTO:
        erros.append('O documento de propriedade excede o limite de 10 MB.')

    return erros


def _montar_comodidades(imovel):
    return [
        ('Wi-Fi', imovel.wifi),
        ('Academia', imovel.academia),
        ('Piscina', imovel.piscina),
        ('Pet Friendly', imovel.pet_friendly),
        ('Ar Condicionado', imovel.ar_condicionado),
        ('Mobiliado', imovel.mobiliado),
        ('Churrasqueira', imovel.churrasqueira),
        ('Varanda', imovel.varanda),
    ]


@proprietario_required
def cadastroimoveis(request):
    form = ImovelForm(request.POST or None)
    arquivos = request.FILES.getlist('foto_uploads')
    documento = request.FILES.get('documento_propriedade_upload')

    if request.method == 'POST':
        for erro in _validar_fotos(arquivos):
            form.add_error(None, erro)
        for erro in _validar_documento(documento):
            form.add_error(None, erro)

        # if (arquivos or documento) and not cloudinary_configurado():
        #     form.add_error(
        #         None,
        #         'Configure CLOUDINARY_CLOUD_NAME, CLOUDINARY_API_KEY e CLOUDINARY_API_SECRET para enviar arquivos.',
        #     )

    if request.method == 'POST' and form.is_valid():
        imovel = form.save(commit=False)
        imovel.proprietario = request.user
        if documento:
            imovel.documento_propriedade = documento
        imovel.save()
        _processar_fotos(imovel, arquivos)
        messages.success(request, 'Imovel cadastrado com sucesso.')
        return redirect('cadastroimoveis')

    return render(request, 'imoveis/cadastroimoveis.html', {'form': form})


@proprietario_required
def detalheimovel(request, imovel_id):
    imovel = get_object_or_404(Imovel.objects.prefetch_related('fotos'), pk=imovel_id, proprietario=request.user)
    comodidades = _montar_comodidades(imovel)
    context = {
        'imovel': imovel,
        'comodidades': comodidades,
        'fotos': imovel.fotos.all(),
    }
    return render(request, 'imoveis/detalheimovel.html', context)


def imovelpublico(request, imovel_id):
    imovel = get_object_or_404(
        Imovel.objects.select_related('proprietario').prefetch_related('fotos'),
        pk=imovel_id,
        status=Imovel.StatusImovel.DISPONIVEL,
    )
    interesse_existente = None
    if request.user.is_authenticated and not request.user.eh_proprietario:
        interesse_existente = InteresseImovel.objects.filter(imovel=imovel, locatario=request.user).first()

    context = {
        'imovel': imovel,
        'comodidades': _montar_comodidades(imovel),
        'fotos': imovel.fotos.all(),
        'interesse_existente': interesse_existente,
    }
    return render(request, 'imoveis/imovelpublico.html', context)


@login_required
def registrarinteresse(request, imovel_id):
    imovel = get_object_or_404(Imovel, pk=imovel_id, status=Imovel.StatusImovel.DISPONIVEL)

    if request.method != 'POST':
        return redirect('imovelpublico', imovel_id=imovel.id)

    if request.user.eh_proprietario:
        messages.error(request, 'Somente contas de locatario podem registrar interesse em um imovel.')
        return redirect('imovelpublico', imovel_id=imovel.id)

    mensagem_interesse = request.POST.get('mensagem_interesse', '').strip()
    interesse, criado = InteresseImovel.objects.get_or_create(
        imovel=imovel,
        locatario=request.user,
        defaults={'mensagem': mensagem_interesse},
    )

    if not criado and mensagem_interesse:
        interesse.mensagem = mensagem_interesse
        interesse.save(update_fields=['mensagem', 'atualizado_em'])

    conversa, conversa_criada = Conversa.objects.get_or_create(
        imovel=imovel,
        proprietario=imovel.proprietario,
        locatario=request.user,
    )

    if mensagem_interesse:
        mensagem = Mensagem.objects.create(
            conversa=conversa,
            remetente=request.user,
            texto=mensagem_interesse,
        )
        conversa.ultima_mensagem_em = mensagem.criada_em
        conversa.save(update_fields=['ultima_mensagem_em', 'atualizada_em'])

    if criado:
        messages.success(request, 'Seu interesse foi registrado. Voce ja pode conversar com o proprietario.')
    elif conversa_criada:
        messages.success(request, 'Abrimos uma conversa com o proprietario para este imovel.')
    else:
        messages.info(request, 'Voce ja tinha registrado interesse neste imovel. A conversa esta aberta.')

    return redirect('chat:conversa', conversa_id=conversa.id)


@proprietario_required
def editarimovel(request, imovel_id):
    imovel = get_object_or_404(Imovel.objects.prefetch_related('fotos'), pk=imovel_id, proprietario=request.user)
    form = ImovelForm(request.POST or None, instance=imovel)
    arquivos = request.FILES.getlist('foto_uploads')
    ids_para_remover = request.POST.getlist('fotos_para_remover')
    documento = request.FILES.get('documento_propriedade_upload')
    remover_documento = request.POST.get('remover_documento_propriedade') == 'on'

    if request.method == 'POST':
        for erro in _validar_fotos(arquivos):
            form.add_error(None, erro)
        for erro in _validar_documento(documento):
            form.add_error(None, erro)

        # if (arquivos or documento) and not cloudinary_configurado():
        #     form.add_error(
        #         None,
        #         'Configure CLOUDINARY_CLOUD_NAME, CLOUDINARY_API_KEY e CLOUDINARY_API_SECRET para enviar arquivos.',
        #     )

    if request.method == 'POST' and form.is_valid():
        imovel = form.save(commit=False)
        if remover_documento:
            imovel.documento_propriedade = None
        elif documento:
            imovel.documento_propriedade = documento
        imovel.save()
        _remover_fotos(imovel, ids_para_remover)
        _processar_fotos(imovel, arquivos)
        messages.success(request, 'Imovel atualizado com sucesso.')
        return redirect('detalheimovel', imovel_id=imovel.id)

    context = {
        'form': form,
        'modo_edicao': True,
        'imovel': imovel,
        'fotos_existentes': imovel.fotos.all(),
    }
    return render(request, 'imoveis/cadastroimoveis.html', context)


def informacoescadastro(request):
    return render(request, 'imoveis/informacoescadastro.html')
