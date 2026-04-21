from django.urls import path
from . import views

urlpatterns = [
    path('cadastroimoveis/', views.cadastroimoveis, name='cadastroimoveis'),
    path('informacoescadastro/', views.informacoescadastro, name='informacoescadastro'),

    
    
]

