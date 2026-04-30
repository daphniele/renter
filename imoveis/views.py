from django.shortcuts import render

from usuarios.decorators import proprietario_required


@proprietario_required
def cadastroimoveis(request):
    return render(request, 'imoveis/cadastroimoveis.html')


def informacoescadastro(request):
    return render(request, 'imoveis/informacoescadastro.html')
