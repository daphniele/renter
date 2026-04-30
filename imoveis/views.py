from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from usuarios.decorators import proprietario_required

from .forms import ImovelForm
from .models import Imovel


@proprietario_required
def cadastroimoveis(request):
    form = ImovelForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        imovel = form.save(commit=False)
        imovel.proprietario = request.user
        imovel.save()
        messages.success(request, 'Imovel cadastrado com sucesso.')
        return redirect('cadastroimoveis')

    return render(request, 'imoveis/cadastroimoveis.html', {'form': form})


@proprietario_required
def detalheimovel(request, imovel_id):
    imovel = get_object_or_404(Imovel, pk=imovel_id, proprietario=request.user)
    comodidades = [
        ('Wi-Fi', imovel.wifi),
        ('Academia', imovel.academia),
        ('Piscina', imovel.piscina),
        ('Pet Friendly', imovel.pet_friendly),
        ('Ar Condicionado', imovel.ar_condicionado),
        ('Mobiliado', imovel.mobiliado),
        ('Churrasqueira', imovel.churrasqueira),
        ('Varanda', imovel.varanda),
    ]
    context = {
        'imovel': imovel,
        'comodidades': comodidades,
    }
    return render(request, 'imoveis/detalheimovel.html', context)


@proprietario_required
def editarimovel(request, imovel_id):
    imovel = get_object_or_404(Imovel, pk=imovel_id, proprietario=request.user)
    form = ImovelForm(request.POST or None, instance=imovel)

    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Imovel atualizado com sucesso.')
        return redirect('detalheimovel', imovel_id=imovel.id)

    context = {
        'form': form,
        'modo_edicao': True,
        'imovel': imovel,
    }
    return render(request, 'imoveis/cadastroimoveis.html', context)


def informacoescadastro(request):
    return render(request, 'imoveis/informacoescadastro.html')
