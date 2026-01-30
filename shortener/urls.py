from django.urls import path
from . import views

app_name = 'shortener'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('create/', views.create_url, name='create_url'),
    path('edit/<int:pk>/', views.edit_url, name='edit_url'),
    path('delete/<int:pk>/', views.delete_url, name='delete_url'),
    path('qr/<int:pk>/', views.generate_qr_code, name='qr_code'),
    path('<str:short_key>/', views.redirect_url, name='redirect_url'),
]
