from django.urls import path
from . import views

app_name = 'flatmates'

urlpatterns = [
    path('find-flatmates/', views.find_flatmates, name='list'),
    path('flatmate/<int:pk>/', views.flatmate_detail, name='detail'),
    path('flatmate/create/', views.flatmate_create, name='create'),
    path('flatmate/edit/<int:pk>/', views.flatmate_edit, name='edit'),
    path('flatmate/delete/<int:pk>/', views.flatmate_delete, name='delete'),
    path('flatmate/toggle-status/<int:pk>/', views.flatmate_toggle_status, name='toggle_status'),
]
