from django.urls import path
from . import views

app_name = 'properties'

urlpatterns = [
    path('find-flats/', views.find_flats, name='list'),
    path('property/<int:pk>/', views.property_detail, name='detail'),
    path('property/create/', views.property_create, name='create'),
    path('property/edit/<int:pk>/', views.property_edit, name='edit'),
    path('property/delete/<int:pk>/', views.property_delete, name='delete'),
    path('property/toggle-status/<int:pk>/', views.property_toggle_status, name='toggle_status'),
]
