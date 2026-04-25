from django.urls import path
from . import views

app_name = 'integration'

urlpatterns = [
    # Main handshake endpoints
    path('initiate/', views.initiate_handshake_view, name='initiate'),
    path('complete/', views.complete_handshake_view, name='complete'),
    
    # Status and monitoring
    path('status/', views.handshake_status_view, name='status'),
]