from django.urls import path

from . import views


app_name = 'chat'

urlpatterns = [
    path('', views.lista_conversas, name='lista'),
    path('<int:conversa_id>/', views.conversa, name='conversa'),
]
