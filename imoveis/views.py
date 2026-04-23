from django.shortcuts import render


def cadastroimoveis(request):
    return render(request, 'imoveis/cadastroimoveis.html')


def informacoescadastro(request):
    return render(request, 'imoveis/informacoescadastro.html')
