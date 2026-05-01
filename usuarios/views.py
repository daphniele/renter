from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme

from imoveis.models import Imovel

from .forms import CadastroForm, LoginForm


def _get_safe_redirect(request, fallback_url):
    next_url = request.POST.get('next') or request.GET.get('next')
    if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        return next_url
    return fallback_url


def entrar(request):
    if request.user.is_authenticated:
        return redirect('usuarios:minha_conta')

    form = LoginForm(request=request, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        login(request, form.get_user())
        messages.success(request, 'Voce entrou na sua conta com sucesso.')
        return redirect(_get_safe_redirect(request, 'usuarios:minha_conta'))

    context = {
        'form': form,
        'next_url': request.GET.get('next', ''),
    }
    return render(request, 'usuarios/entrar.html', context)


def cadastro(request):
    if request.user.is_authenticated:
        return redirect('usuarios:minha_conta')

    form = CadastroForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        usuario = form.save()
        login(request, usuario, backend='usuarios.auth_backends.EmailBackend')
        messages.success(request, 'Conta criada com sucesso. Bem-vindo(a) a Renter.')
        return redirect(_get_safe_redirect(request, 'usuarios:minha_conta'))

    context = {
        'form': form,
        'next_url': request.GET.get('next', ''),
    }
    return render(request, 'usuarios/cadastro.html', context)


@login_required
def sair(request):
    logout(request)
    messages.success(request, 'Sua sessao foi encerrada com seguranca.')
    return redirect('index')


@login_required
def minha_conta(request):
    imoveis = (
        Imovel.objects.filter(proprietario=request.user).prefetch_related('fotos')
        if request.user.eh_proprietario else Imovel.objects.none()
    )
    context = {
        'imoveis': imoveis,
    }
    return render(request, 'usuarios/minha_conta.html', context)
