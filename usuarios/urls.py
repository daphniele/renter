from django.urls import path

from . import views


app_name = 'usuarios'

urlpatterns = [
    path('entrar/', views.entrar, name='entrar'),
    path('cadastro/', views.cadastro, name='cadastro'),
    path('sair/', views.sair, name='sair'),
    path('minha-conta/', views.minha_conta, name='minha_conta'),
    path('dados-cadastrais/', views.dados_cadastrais, name='dados_cadastrais'),
]
