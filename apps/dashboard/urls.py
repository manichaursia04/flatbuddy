from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('dashboard/', views.overview, name='overview'),
    path('dashboard/my-listings/', views.my_listings, name='my_listings'),
    path('dashboard/my-requests/', views.my_requests, name='my_requests'),
    path('dashboard/saved/', views.saved_items, name='saved'),
    path('dashboard/messages/', views.messages_inbox, name='messages'),
    path('dashboard/enquiries/', views.enquiries_view, name='enquiries'),
    path('dashboard/analytics/', views.analytics_view, name='analytics'),
    path('dashboard/profile/', views.profile_view, name='profile'),
    path('dashboard/settings/', views.settings_view, name='settings'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin-dashboard/action/<str:action_type>/<int:pk>/', views.admin_action, name='admin_action'),
]
