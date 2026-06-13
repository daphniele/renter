from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from contratos.models import ContratoLocacao

from .models import Conversa, Mensagem, MensagemLeitura


def _conversas_do_usuario(usuario):
    return (
        Conversa.objects
        .select_related('imovel', 'proprietario', 'locatario')
        .filter(Q(proprietario=usuario) | Q(locatario=usuario))
    )


@login_required
def lista_conversas(request):
    conversas = _conversas_do_usuario(request.user).prefetch_related('mensagens')
    return render(request, 'chat/lista.html', {'conversas': conversas})


@login_required
def conversa(request, conversa_id):
    conversa_obj = get_object_or_404(
        _conversas_do_usuario(request.user),
        pk=conversa_id,
    )

    if request.method == 'POST':
        texto = request.POST.get('texto', '').strip()

        if conversa_obj.status != Conversa.StatusConversa.ATIVA:
            messages.error(request, 'Esta conversa nao esta ativa.')
            return redirect('chat:conversa', conversa_id=conversa_obj.id)

        if not texto:
            messages.error(request, 'Escreva uma mensagem antes de enviar.')
            return redirect('chat:conversa', conversa_id=conversa_obj.id)

        mensagem = Mensagem.objects.create(
            conversa=conversa_obj,
            remetente=request.user,
            texto=texto,
        )
        conversa_obj.ultima_mensagem_em = mensagem.criada_em or timezone.now()
        conversa_obj.save(update_fields=['ultima_mensagem_em', 'atualizada_em'])
        return redirect('chat:conversa', conversa_id=conversa_obj.id)

    mensagens = conversa_obj.mensagens.select_related('remetente').all()
    mensagens_nao_lidas = mensagens.exclude(remetente=request.user).exclude(leituras__usuario=request.user)
    leituras = [
        MensagemLeitura(mensagem=mensagem, usuario=request.user)
        for mensagem in mensagens_nao_lidas
    ]
    if leituras:
        MensagemLeitura.objects.bulk_create(leituras, ignore_conflicts=True)

    outro_usuario = conversa_obj.locatario if request.user == conversa_obj.proprietario else conversa_obj.proprietario
    contrato_da_conversa = (
        ContratoLocacao.objects
        .filter(imovel=conversa_obj.imovel, proprietario=conversa_obj.proprietario, locatario=conversa_obj.locatario)
        .order_by('-criado_em')
        .first()
    )
    contrato_visivel = contrato_da_conversa
    if request.user == conversa_obj.locatario and contrato_visivel and contrato_visivel.status == ContratoLocacao.StatusContrato.RASCUNHO:
        contrato_visivel = None
    contrato_editavel = (
        contrato_da_conversa
        and contrato_da_conversa.status in {
            ContratoLocacao.StatusContrato.RASCUNHO,
            ContratoLocacao.StatusContrato.ALTERACOES_SOLICITADAS,
        }
    )
    contrato_pendente_revisao = (
        contrato_visivel
        and request.user == conversa_obj.locatario
        and contrato_visivel.status == ContratoLocacao.StatusContrato.PENDENTE_ASSINATURA
    )
    contrato_pendente_aprovacao_locador = (
        contrato_da_conversa
        and request.user == conversa_obj.proprietario
        and contrato_da_conversa.status == ContratoLocacao.StatusContrato.APROVADO_LOCATARIO
    )

    context = {
        'conversa': conversa_obj,
        'mensagens': mensagens,
        'outro_usuario': outro_usuario,
        'contrato_da_conversa': contrato_da_conversa,
        'contrato_visivel': contrato_visivel,
        'contrato_editavel': contrato_editavel,
        'contrato_pendente_revisao': contrato_pendente_revisao,
        'contrato_pendente_aprovacao_locador': contrato_pendente_aprovacao_locador,
    }
    return render(request, 'chat/conversa.html', context)
