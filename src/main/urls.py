from django.urls import path
from django.views.generic import TemplateView, RedirectView
from .views import (
    HomePageView,
    ListaVeiculosView,
    ListaClientesView,
    DetalhesOSView,
    CadastroOSView,
    EditarOSView,
    CadastroVeiculoView,
    EditarVeiculoView,
    CadastroClienteView,
    EditarClienteView,
    DeletarClienteView,
    DeletarVeiculoView,
    MetricasView,
    FaturamentoView,
    ContatoView,
    avancar_status_os,
    LoginView,
    LogoutView,
    SuporteView,
    gerar_link_rastreamento,
    RastreamentoOSPublicaView,
)

urlpatterns = [
    path('', TemplateView.as_view(template_name='main/landing.html'), name='landing'),
    path('dashboard/', HomePageView.as_view(), name='index'),
    
    # Autenticação
    path('login/', LoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('contato/', ContatoView.as_view(), name='contato'),
    path('suporte/', SuporteView.as_view(), name='suporte'),
    path('cadastro/', RedirectView.as_view(pattern_name='contato', permanent=False), name='cadastro'),
    path('metricas/', MetricasView.as_view(), name='metricas'),
    path('metricas/faturamento/', FaturamentoView.as_view(), name='faturamento'),
    
    # Ordens de Serviço
    path('os/nova/', CadastroOSView.as_view(), name='cadastro_os'),
    path('os/<int:pk>/', DetalhesOSView.as_view(), name='detalhes_os'),
    path('os/<int:pk>/editar/', EditarOSView.as_view(), name='editar_os'),
    path('os/<int:pk>/avancar-status/', avancar_status_os, name='avancar_status_os'),
    path('os/<int:pk>/gerar-link/', gerar_link_rastreamento, name='gerar_link_rastreamento'),
    path('rastreamento/<str:token>/', RastreamentoOSPublicaView.as_view(), name='rastreamento_publica'),
    
    # Veículos
    path('veiculos/', ListaVeiculosView.as_view(), name='lista_veiculos'),
    path('veiculos/novo/', CadastroVeiculoView.as_view(), name='cadastro_veiculo'),
    path('veiculos/<int:pk>/editar/', EditarVeiculoView.as_view(), name='editar_veiculo'),
    path('veiculos/<int:pk>/deletar/', DeletarVeiculoView.as_view(), name='deletar_veiculo'),
    
    # Clientes
    path('clientes/', ListaClientesView.as_view(), name='lista_clientes'),
    path('clientes/novo/', CadastroClienteView.as_view(), name='cadastro_cliente'),
    path('clientes/<int:pk>/editar/', EditarClienteView.as_view(), name='editar_cliente'),
    path('clientes/<int:pk>/deletar/', DeletarClienteView.as_view(), name='deletar_cliente'),
]
