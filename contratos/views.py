from datetime import date
from decimal import Decimal
from uuid import uuid4

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from chat.models import Conversa, Mensagem
from imoveis.models import Imovel

from .forms import ContratoLocacaoForm
from .models import ContratoLocacao


def _nome_usuario(usuario):
    return usuario.nome_completo or usuario.email


def _somar_meses(data, meses):
    mes = data.month - 1 + meses
    ano = data.year + mes // 12
    mes = mes % 12 + 1
    dias_do_mes = [31, 29 if ano % 4 == 0 and (ano % 100 != 0 or ano % 400 == 0) else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    dia = min(data.day, dias_do_mes[mes - 1])
    return date(ano, mes, dia)


def _numero_contrato():
    ano = timezone.now().year
    return f'RT-{ano}-{uuid4().hex[:8].upper()}'


def _rascunho_da_conversa(conversa):
    contrato_existente = (
        ContratoLocacao.objects
        .filter(imovel=conversa.imovel, proprietario=conversa.proprietario, locatario=conversa.locatario)
        .order_by('-criado_em')
        .first()
    )
    if contrato_existente:
        return contrato_existente

    hoje = timezone.localdate()
    contrato, _ = ContratoLocacao.objects.get_or_create(
        imovel=conversa.imovel,
        proprietario=conversa.proprietario,
        locatario=conversa.locatario,
        status=ContratoLocacao.StatusContrato.RASCUNHO,
        defaults={
            'numero_contrato': _numero_contrato(),
            'proprietario_nome_snapshot': _nome_usuario(conversa.proprietario),
            'proprietario_email_snapshot': conversa.proprietario.email,
            'locatario_nome_snapshot': _nome_usuario(conversa.locatario),
            'locatario_email_snapshot': conversa.locatario.email,
            'endereco_imovel_snapshot': conversa.imovel.endereco_completo,
            'titulo_imovel_snapshot': conversa.imovel.titulo,
            'data_inicio': hoje,
            'data_fim': _somar_meses(hoje, 30),
            'valor_aluguel': conversa.imovel.aluguel_mensal,
            'valor_condominio': conversa.imovel.condominio,
            'valor_iptu': conversa.imovel.iptu,
            'dia_vencimento': 5,
            'multa_atraso_percentual': 10,
            'juros_dia_percentual': Decimal('0.33'),
            'tipo_garantia': ContratoLocacao.TipoGarantia.SEGURO_FIANCA,
            'indice_reajuste': ContratoLocacao.IndiceReajuste.IGPM,
            'frequencia_reajuste_meses': 12,
        },
    )
    return contrato


def _contratos_do_usuario(usuario):
    return ContratoLocacao.objects.select_related(
        'imovel', 'proprietario', 'locatario', 'termino_solicitado_por', 'termino_aprovado_por',
    ).filter(proprietario=usuario)


def _contratos_visiveis_ao_usuario(usuario):
    return ContratoLocacao.objects.select_related(
        'imovel', 'proprietario', 'locatario', 'termino_solicitado_por', 'termino_aprovado_por',
    ).filter(locatario=usuario).exclude(
        status=ContratoLocacao.StatusContrato.RASCUNHO,
    )


def _contratos_das_partes(usuario):
    return ContratoLocacao.objects.filter(Q(proprietario=usuario) | Q(locatario=usuario))


def _contexto_termino(contrato, usuario):
    contrato_ativo = contrato.status == ContratoLocacao.StatusContrato.ATIVO
    return {
        'pode_solicitar_termino': contrato_ativo and not contrato.termino_solicitado_por_id,
        'pode_aprovar_termino': (
            contrato_ativo
            and contrato.termino_solicitado_por_id
            and contrato.termino_solicitado_por_id != usuario.id
        ),
        'termino_solicitado_pelo_usuario': (
            contrato_ativo and contrato.termino_solicitado_por_id == usuario.id
        ),
    }


def _redirecionar_para_contrato(contrato, usuario):
    if usuario == contrato.proprietario:
        return redirect('contratos:editar', contrato_id=contrato.id)
    return redirect('contratos:revisar', contrato_id=contrato.id)


def _conversa_do_contrato(contrato):
    return Conversa.objects.filter(
        imovel=contrato.imovel,
        proprietario=contrato.proprietario,
        locatario=contrato.locatario,
    ).first()


def _registrar_mensagem_contrato(conversa, remetente, texto):
    mensagem = Mensagem.objects.create(
        conversa=conversa,
        remetente=remetente,
        tipo=Mensagem.TipoMensagem.SISTEMA,
        texto=texto,
    )
    conversa.ultima_mensagem_em = mensagem.criada_em or timezone.now()
    conversa.save(update_fields=['ultima_mensagem_em', 'atualizada_em'])
    return mensagem


def _encerrar_outras_conversas_do_imovel(contrato):
    conversas = Conversa.objects.filter(imovel=contrato.imovel).exclude(
        proprietario=contrato.proprietario,
        locatario=contrato.locatario,
    )
    for conversa in conversas:
        if conversa.status == Conversa.StatusConversa.ENCERRADA:
            continue
        _registrar_mensagem_contrato(
            conversa,
            contrato.proprietario,
            'Este imovel foi locado e esta conversa foi encerrada.',
        )
        conversa.status = Conversa.StatusConversa.ENCERRADA
        conversa.save(update_fields=['status', 'atualizada_em'])


def _contrato_editavel_pelo_proprietario(contrato):
    return contrato.status in {
        ContratoLocacao.StatusContrato.RASCUNHO,
        ContratoLocacao.StatusContrato.ALTERACOES_SOLICITADAS,
    }


def _campos_pendentes_cadastro(usuario):
    campos = {
        'nome completo': usuario.nome_completo,
        'e-mail': usuario.email,
        'CPF': usuario.cpf,
        'data de nascimento': usuario.data_nascimento,
        'telefone': usuario.telefone,
        'endereço atual': usuario.endereco_atual,
    }
    return [nome for nome, valor in campos.items() if not valor]


def _bloquear_contrato_por_cadastro_incompleto(request, usuario):
    campos_pendentes = _campos_pendentes_cadastro(usuario)
    if not campos_pendentes:
        return False

    messages.error(
        request,
        f'Complete seu cadastro antes de fechar o contrato. Campos pendentes: {", ".join(campos_pendentes)}.',
    )
    return True


@login_required
def iniciar_por_conversa(request, conversa_id):
    conversa = get_object_or_404(
        Conversa.objects.select_related('imovel', 'proprietario', 'locatario'),
        pk=conversa_id,
    )

    if request.user != conversa.proprietario:
        raise PermissionDenied

    contrato = _rascunho_da_conversa(conversa)
    return redirect('contratos:editar', contrato_id=contrato.id)


@login_required
def editar(request, contrato_id):
    contrato = get_object_or_404(_contratos_do_usuario(request.user), pk=contrato_id)
    conversa = _conversa_do_contrato(contrato)
    pode_editar = _contrato_editavel_pelo_proprietario(contrato)

    if request.method == 'POST':
        if not pode_editar:
            messages.error(request, 'Este contrato ja foi enviado ou aprovado e nao pode ser alterado.')
            return redirect('contratos:editar', contrato_id=contrato.id)

        form = ContratoLocacaoForm(request.POST, instance=contrato)
        if form.is_valid():
            status_anterior = contrato.status
            contrato = form.save()
            acao = request.POST.get('acao')

            if acao == 'publicar':
                contrato.status = ContratoLocacao.StatusContrato.PENDENTE_ASSINATURA
                contrato.save(update_fields=['status', 'atualizado_em'])
                if conversa:
                    url_contrato = request.build_absolute_uri(reverse('contratos:revisar', args=[contrato.id]))
                    _registrar_mensagem_contrato(
                        conversa,
                        contrato.proprietario,
                        f'Contrato atualizado para revisao.\nAcesse: {url_contrato}'
                        if status_anterior == ContratoLocacao.StatusContrato.ALTERACOES_SOLICITADAS
                        else f'Contrato publicado para revisao.\nAcesse: {url_contrato}',
                    )
                messages.success(
                    request,
                    'Contrato atualizado para o locatario revisar.'
                    if status_anterior == ContratoLocacao.StatusContrato.ALTERACOES_SOLICITADAS
                    else 'Contrato publicado para o locatario revisar.',
                )
            else:
                messages.success(request, 'Alteracoes salvas no contrato.')

            return redirect('contratos:editar', contrato_id=contrato.id)
    else:
        form = ContratoLocacaoForm(instance=contrato, disabled=not pode_editar)

    context = {
        'contrato': contrato,
        'conversa': conversa,
        'form': form,
        'pode_editar': pode_editar,
        'pode_enviar_para_revisao': pode_editar,
        'pode_aprovar_proprietario': contrato.status == ContratoLocacao.StatusContrato.APROVADO_LOCATARIO,
        'texto_botao_publicar': (
            'Enviar versao atualizada'
            if contrato.status == ContratoLocacao.StatusContrato.ALTERACOES_SOLICITADAS
            else 'Publicar para revisao'
        ),
    }
    context.update(_contexto_termino(contrato, request.user))
    return render(request, 'contratos/editar.html', context)


@login_required
def revisar(request, contrato_id):
    contrato = get_object_or_404(_contratos_visiveis_ao_usuario(request.user), pk=contrato_id)
    conversa = _conversa_do_contrato(contrato)
    form = ContratoLocacaoForm(instance=contrato, disabled=True)

    context = {
        'contrato': contrato,
        'conversa': conversa,
        'form': form,
        'pode_revisar': contrato.status == ContratoLocacao.StatusContrato.PENDENTE_ASSINATURA,
    }
    context.update(_contexto_termino(contrato, request.user))
    return render(request, 'contratos/editar.html', context)


@login_required
def solicitar_alteracoes(request, contrato_id):
    contrato = get_object_or_404(_contratos_visiveis_ao_usuario(request.user), pk=contrato_id)

    if contrato.status != ContratoLocacao.StatusContrato.PENDENTE_ASSINATURA:
        messages.error(request, 'Este contrato nao esta aguardando revisao.')
        return redirect('contratos:revisar', contrato_id=contrato.id)

    texto = request.POST.get('texto', '').strip()
    if not texto:
        messages.error(request, 'Escreva quais alteracoes voce quer solicitar.')
        return redirect('contratos:revisar', contrato_id=contrato.id)

    contrato.status = ContratoLocacao.StatusContrato.ALTERACOES_SOLICITADAS
    contrato.save(update_fields=['status', 'atualizado_em'])

    conversa = _conversa_do_contrato(contrato)
    if conversa:
        _registrar_mensagem_contrato(
            conversa,
            contrato.locatario,
            f'Solicitacao de alteracoes no contrato {contrato.numero_contrato}:\n{texto}',
        )

    messages.success(request, 'Pedido de alteracoes enviado ao proprietario.')
    return redirect('chat:conversa', conversa_id=conversa.id) if conversa else redirect('contratos:revisar', contrato_id=contrato.id)


@login_required
def aprovar(request, contrato_id):
    contrato = get_object_or_404(_contratos_visiveis_ao_usuario(request.user), pk=contrato_id)

    if contrato.status != ContratoLocacao.StatusContrato.PENDENTE_ASSINATURA:
        messages.error(request, 'Este contrato nao esta aguardando aprovacao.')
        return redirect('contratos:revisar', contrato_id=contrato.id)

    if _bloquear_contrato_por_cadastro_incompleto(request, request.user):
        return redirect('usuarios:minha_conta')

    contrato.status = ContratoLocacao.StatusContrato.APROVADO_LOCATARIO
    contrato.save(update_fields=['status', 'atualizado_em'])

    conversa = _conversa_do_contrato(contrato)
    if conversa:
        _registrar_mensagem_contrato(
            conversa,
            contrato.locatario,
            f'Contrato {contrato.numero_contrato} aprovado pelo locatario. Aguardando aprovacao final do proprietario.',
        )

    messages.success(request, 'Contrato aprovado. Aguardando aprovacao final do proprietario.')
    return redirect('contratos:revisar', contrato_id=contrato.id)


@login_required
def aprovar_proprietario(request, contrato_id):
    contrato = get_object_or_404(_contratos_do_usuario(request.user), pk=contrato_id)

    if contrato.status != ContratoLocacao.StatusContrato.APROVADO_LOCATARIO:
        messages.error(request, 'Este contrato ainda nao esta pronto para aprovacao final.')
        return redirect('contratos:editar', contrato_id=contrato.id)

    if _bloquear_contrato_por_cadastro_incompleto(request, request.user):
        return redirect('usuarios:minha_conta')

    contrato.status = ContratoLocacao.StatusContrato.ATIVO
    contrato.assinado_em = timezone.now()
    contrato.save(update_fields=['status', 'assinado_em', 'atualizado_em'])

    contrato.imovel.status = Imovel.StatusImovel.LOCADO
    contrato.imovel.save(update_fields=['status', 'atualizado_em'])
    _encerrar_outras_conversas_do_imovel(contrato)

    conversa = _conversa_do_contrato(contrato)
    if conversa:
        _registrar_mensagem_contrato(
            conversa,
            contrato.proprietario,
            f'Contrato {contrato.numero_contrato} aprovado pelo proprietario. Imovel marcado como locado.',
        )

    messages.success(request, 'Contrato aprovado pelas duas partes. Imovel marcado como locado.')
    return redirect('contratos:editar', contrato_id=contrato.id)


@login_required
@require_POST
def solicitar_termino(request, contrato_id):
    with transaction.atomic():
        contrato = get_object_or_404(
            _contratos_das_partes(request.user).select_for_update(),
            pk=contrato_id,
        )

        if contrato.status != ContratoLocacao.StatusContrato.ATIVO:
            messages.error(request, 'Somente contratos ativos podem ter o termino solicitado.')
            return _redirecionar_para_contrato(contrato, request.user)

        if contrato.termino_solicitado_por_id:
            messages.info(request, 'Ja existe uma solicitacao de termino aguardando aprovacao.')
            return _redirecionar_para_contrato(contrato, request.user)

        contrato.termino_solicitado_por = request.user
        contrato.termino_solicitado_em = timezone.now()
        contrato.save(update_fields=['termino_solicitado_por', 'termino_solicitado_em', 'atualizado_em'])

        conversa = _conversa_do_contrato(contrato)
        if conversa:
            _registrar_mensagem_contrato(
                conversa,
                request.user,
                f'{_nome_usuario(request.user)} solicitou o termino da locacao do contrato '
                f'{contrato.numero_contrato}. Aguardando aprovacao da outra parte.',
            )

    messages.success(request, 'Solicitacao de termino enviada. A outra parte precisa aprovar.')
    return _redirecionar_para_contrato(contrato, request.user)


@login_required
@require_POST
def aprovar_termino(request, contrato_id):
    with transaction.atomic():
        contrato = get_object_or_404(
            _contratos_das_partes(request.user).select_for_update(),
            pk=contrato_id,
        )

        if contrato.status != ContratoLocacao.StatusContrato.ATIVO:
            messages.error(request, 'Este contrato nao esta ativo.')
            return _redirecionar_para_contrato(contrato, request.user)

        if not contrato.termino_solicitado_por_id:
            messages.error(request, 'Nao existe solicitacao de termino para aprovar.')
            return _redirecionar_para_contrato(contrato, request.user)

        if contrato.termino_solicitado_por_id == request.user.id:
            messages.error(request, 'A solicitacao precisa ser aprovada pela outra parte do contrato.')
            return _redirecionar_para_contrato(contrato, request.user)

        agora = timezone.now()
        contrato.status = ContratoLocacao.StatusContrato.ENCERRADO
        contrato.encerrado_em = agora
        contrato.termino_aprovado_por = request.user
        contrato.termino_aprovado_em = agora
        contrato.save(update_fields=[
            'status', 'encerrado_em', 'termino_aprovado_por', 'termino_aprovado_em', 'atualizado_em',
        ])

        imovel = Imovel.objects.select_for_update().get(pk=contrato.imovel_id)
        existe_outro_contrato_ativo = ContratoLocacao.objects.filter(
            imovel=imovel,
            status=ContratoLocacao.StatusContrato.ATIVO,
        ).exclude(pk=contrato.pk).exists()
        if not existe_outro_contrato_ativo:
            imovel.status = Imovel.StatusImovel.DISPONIVEL
            imovel.save(update_fields=['status', 'atualizado_em'])

        conversa = _conversa_do_contrato(contrato)
        if conversa:
            _registrar_mensagem_contrato(
                conversa,
                request.user,
                f'Termino da locacao do contrato {contrato.numero_contrato} aprovado por '
                f'{_nome_usuario(request.user)}. O contrato foi encerrado.',
            )

    messages.success(request, 'Termino aprovado. O contrato foi encerrado.')
    return _redirecionar_para_contrato(contrato, request.user)
