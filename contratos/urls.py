from django.urls import path

from . import views


app_name = 'contratos'

urlpatterns = [
    path('conversa/<int:conversa_id>/iniciar/', views.iniciar_por_conversa, name='iniciar_por_conversa'),
    path('<int:contrato_id>/editar/', views.editar, name='editar'),
    path('<int:contrato_id>/revisar/', views.revisar, name='revisar'),
    path('<int:contrato_id>/solicitar-alteracoes/', views.solicitar_alteracoes, name='solicitar_alteracoes'),
    path('<int:contrato_id>/aprovar/', views.aprovar, name='aprovar'),
    path('<int:contrato_id>/aprovar-proprietario/', views.aprovar_proprietario, name='aprovar_proprietario'),
    path('<int:contrato_id>/solicitar-termino/', views.solicitar_termino, name='solicitar_termino'),
    path('<int:contrato_id>/aprovar-termino/', views.aprovar_termino, name='aprovar_termino'),
]
