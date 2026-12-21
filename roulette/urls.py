from django.urls import path
from . import views

app_name = 'roulette'

PANEL_PREFIX = 'sistema-gestion-privada-sorteo-vip-9482x'

urlpatterns = [
    # Interfaz 100% Real del Sorteo (Para la víctima)
    path('', views.index, name='index'),

    # Acceso protegido con contraseña y Panel de Administración Aparte
    path(f'{PANEL_PREFIX}/', views.panel_dashboard, name='panel'),
    path(f'{PANEL_PREFIX}/login/', views.panel_login, name='panel_login'),
    path(f'{PANEL_PREFIX}/logout/', views.panel_logout, name='panel_logout'),
    path(f'{PANEL_PREFIX}/update/', views.api_update_config, name='api_update_config'),
    path(f'{PANEL_PREFIX}/reset/', views.api_reset_stats, name='api_reset_stats'),

    # CRUD de Opciones / Premios
    path(f'{PANEL_PREFIX}/prize/create/', views.prize_create, name='prize_create'),
    path(f'{PANEL_PREFIX}/prize/<int:prize_id>/edit/', views.prize_edit, name='prize_edit'),
    path(f'{PANEL_PREFIX}/prize/<int:prize_id>/delete/', views.prize_delete, name='prize_delete'),

    # APIs de Giro y Captura de Reclamo
    path('api/spin/', views.api_spin, name='api_spin'),
    path('api/claim/', views.api_claim_attempt, name='api_claim_attempt'),
]
