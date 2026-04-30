from django.urls import path
from . import views

urlpatterns = [
    path('cadastroimoveis/', views.cadastroimoveis, name='cadastroimoveis'),
    path('imoveis/<int:imovel_id>/', views.detalheimovel, name='detalheimovel'),
    path('imoveis/<int:imovel_id>/editar/', views.editarimovel, name='editarimovel'),
    path('informacoescadastro/', views.informacoescadastro, name='informacoescadastro'),
]
