from django.urls import path, include
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('institucional/', views.institucional, name='institucional'),
  
    
]
