from django.urls import path
from . import views

app_name = 'chat'

urlpatterns = [
    path('start/<int:user_id>/', views.start_conversation, name='start'),
    path('send/<int:conversation_id>/', views.send_message_http, name='send_http'),
]
