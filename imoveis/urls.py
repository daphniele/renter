from django.urls import path
from . import views

urlpatterns = [
    path('cadastroimoveis/', views.cadastroimoveis, name='cadastroimoveis'),
    path('anuncios/<int:imovel_id>/', views.imovelpublico, name='imovelpublico'),
    path('anuncios/<int:imovel_id>/interesse/', views.registrarinteresse, name='registrarinteresse'),
    path('imoveis/<int:imovel_id>/', views.detalheimovel, name='detalheimovel'),
    path('imoveis/<int:imovel_id>/editar/', views.editarimovel, name='editarimovel'),
    path('informacoescadastro/', views.informacoescadastro, name='informacoescadastro'),
]
