from django.urls import path

from .api_views import PanelLoginView, panel_logout, perfil

urlpatterns = [
    path('login/', PanelLoginView.as_view(), name='panel_login'),
    path('logout/', panel_logout, name='panel_logout'),
    path('perfil/', perfil, name='panel_perfil'),
]
