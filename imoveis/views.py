from django.shortcuts import render

# Create your views here.

def cadastroimoveis(request):
    return render (request, 'cadastroimoveis.html')

def informacoescadastro(request):
    return render (request, 'informacoescadastro.html')

