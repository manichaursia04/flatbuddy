from django.urls import path
from . import views

app_name = 'interactions'

urlpatterns = [
    path('favorite/<str:item_type>/<int:pk>/', views.toggle_favorite, name='toggle_favorite'),
    path('enquiry/<str:item_type>/<int:pk>/', views.send_enquiry, name='send_enquiry'),
    path('report/', views.submit_report, name='submit_report'),
    path('block/<int:user_id>/', views.block_user, name='block_user'),
    path('notifications/read/', views.mark_notifications_read, name='mark_notifications_read'),
]
