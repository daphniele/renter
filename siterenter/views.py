from django.shortcuts import render

from imoveis.models import Imovel

from .forms import BuscaImovelForm

def index(request):
    form = BuscaImovelForm(request.GET or None)
    imoveis = Imovel.objects.filter(status=Imovel.StatusImovel.DISPONIVEL).prefetch_related('fotos')
    filtros_aplicados = 0

    if form.is_valid():
        bairro = form.cleaned_data.get('bairro')
        tipo_imovel = form.cleaned_data.get('tipo_imovel')
        preco_max = form.cleaned_data.get('preco_max')
        quartos_min = form.cleaned_data.get('quartos_min')

        if bairro:
            imoveis = imoveis.filter(bairro=bairro)
            filtros_aplicados += 1
        if tipo_imovel:
            imoveis = imoveis.filter(tipo_imovel=tipo_imovel)
            filtros_aplicados += 1
        if preco_max is not None:
            imoveis = imoveis.filter(aluguel_mensal__lte=preco_max)
            filtros_aplicados += 1
        if quartos_min is not None:
            imoveis = imoveis.filter(quartos__gte=quartos_min)
            filtros_aplicados += 1
    else:
        form = BuscaImovelForm()

    context = {
        'form_busca': form,
        'imoveis': imoveis,
        'total_resultados': imoveis.count(),
        'filtros_aplicados': filtros_aplicados,
    }
    return render(request, 'siterenter/index.html', context)


def institucional(request):
    return render(request, 'siterenter/institucional.html')
