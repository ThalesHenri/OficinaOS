from django.shortcuts import redirect
from django.views.generic import ListView, DetailView, CreateView, UpdateView, TemplateView, RedirectView, DeleteView
from django.urls import reverse_lazy
from django.db.models import Q, Sum, Avg
from django.shortcuts import get_object_or_404
from django.contrib.auth.views import LoginView as AuthLoginView, LogoutView as AuthLogoutView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.utils import timezone
from .emailSender import EmailSender
from main.models import OrdemServico, Veiculo, Cliente, Contato, Peca
from main.forms import OrdemServicoForm, VeiculoForm, ClienteForm, ContatoForm, SupportForm
from decimal import Decimal


class HomePageView(LoginRequiredMixin, ListView):
    """Dashboard principal com OS com filtro por status"""
    model = OrdemServico
    template_name = 'main/index.html'
    context_object_name = 'os_ativas'
    paginate_by = 20
    
    def get_queryset(self):
        queryset = OrdemServico.objects.select_related(
            'veiculo', 'cliente'
        ).filter(user=self.request.user).order_by('-data_entrada')
        
        # Filtro por status via query parameter
        status = self.request.GET.get('status')
        prioridade = self.request.GET.get('prioridade', '')
        
        if status == 'pendente':
            queryset = queryset.filter(status='pendente')
        elif status == 'em_andamento':
            queryset = queryset.filter(status='em_andamento')
            if prioridade in [choice[0] for choice in OrdemServico.PRIORIDADE_CHOICES]:
                queryset = queryset.filter(prioridade=prioridade)
        elif status == 'concluida':
            queryset = queryset.filter(status='concluida')
        elif status == 'aguardando_pecas':
            queryset = queryset.filter(status='aguardando_pecas')
        elif status == 'cancelada':
            queryset = queryset.filter(status='cancelada')
        else:
            # Por padrão, mostra pendente, em andamento e aguardando
            queryset = queryset.filter(
                status__in=['pendente', 'em_andamento', 'aguardando_pecas']
            )
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        status_filter = self.request.GET.get('status', '')
        prioridade = self.request.GET.get('prioridade', '')
        prioridade_labels = {
            'baixa': 'Baixa',
            'media': 'Média',
            'alta': 'Alta',
            'urgente': 'Urgente',
        }
        context['status_filter'] = status_filter
        context['priority_filter'] = prioridade if status_filter == 'em_andamento' else ''
        context['priority_label'] = prioridade_labels.get(prioridade, '')
        return context


class ListaVeiculosView(LoginRequiredMixin, ListView):
    """Lista de veículos com busca"""
    model = Veiculo
    template_name = 'main/lista_veiculos.html'
    context_object_name = 'veiculos'
    paginate_by = 20
    
    def get_queryset(self):
        queryset = Veiculo.objects.select_related(
            'cliente'
        ).filter(user=self.request.user).order_by('-data_cadastro')
        
        # Busca por placa, modelo ou cliente
        busca = self.request.GET.get('q')
        if busca:
            queryset = queryset.filter(
                Q(placa__icontains=busca) | 
                Q(modelo__icontains=busca) |
                Q(cliente__nome__icontains=busca)
            )
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['busca'] = self.request.GET.get('q', '')
        return context


class ListaClientesView(LoginRequiredMixin, ListView):
    """Lista de clientes com informações de contato"""
    model = Cliente
    template_name = 'main/lista_clientes.html'
    context_object_name = 'clientes'
    paginate_by = 20
    
    def get_queryset(self):
        queryset = Cliente.objects.prefetch_related(
            'veiculos', 'ordens_servico'
        ).filter(user=self.request.user).order_by('-data_cadastro')
        
        # Busca por nome, whatsapp ou email
        busca = self.request.GET.get('q')
        if busca:
            queryset = queryset.filter(
                Q(nome__icontains=busca) | 
                Q(whatsapp__icontains=busca) |
                Q(email__icontains=busca)
            )
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['busca'] = self.request.GET.get('q', '')
        return context


class DetalhesOSView(LoginRequiredMixin, DetailView):
    """Detalhes completos de uma ordem de serviço"""
    model = OrdemServico
    template_name = 'main/detalhes_os.html'
    context_object_name = 'os'
    
    def get_queryset(self):
        return OrdemServico.objects.select_related(
            'veiculo', 'cliente'
        ).filter(user=self.request.user)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        os_obj = context['os']
        if os_obj.access_token:
            from django.urls import reverse
            tracking_path = reverse('rastreamento_publica', args=[os_obj.access_token])
            context['tracking_link'] = self.request.build_absolute_uri(tracking_path)
        pecas = os_obj.pecas.all()
        context['pecas'] = pecas
        context['total_pecas'] = sum([p.valor_total for p in pecas]) if pecas else 0
        return context


class CadastroOSView(LoginRequiredMixin, CreateView):
    """Criar nova ordem de serviço"""
    model = OrdemServico
    form_class = OrdemServicoForm
    template_name = 'main/cadastro_os.html'
    
    def form_valid(self, form):
        form.instance.user = self.request.user
        # Define o cliente baseado no veículo selecionado
        veiculo = form.cleaned_data.get('veiculo')
        if veiculo:
            form.instance.cliente = veiculo.cliente
        response = super().form_valid(form)

        # Processa peças enviadas via POST (nomes repetidos)
        nomes = self.request.POST.getlist('peca_nome')
        qtds = self.request.POST.getlist('peca_qtd')
        vals = self.request.POST.getlist('peca_valor')

        # Cria objetos Peca
        for nome, qtd, val in zip(nomes, qtds, vals):
            if nome.strip():
                try:
                    quantidade = int(qtd) if qtd else 1
                except Exception:
                    quantidade = 1
                try:
                    valor_unitario = Decimal(val.replace(',', '.')) if val else Decimal('0.00')
                except Exception:
                    valor_unitario = Decimal('0.00')
                Peca.objects.create(ordem=self.object, nome=nome.strip(), quantidade=quantidade, valor_unitario=valor_unitario)

        # Recalcula total após criar peças
        self.object.save()

        messages.success(self.request, f'OS #{self.object.id} criada com sucesso!')
        return response
    
    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        # Filtrar veículos apenas do usuário logado
        form.fields['veiculo'].queryset = Veiculo.objects.filter(user=self.request.user)
        return form
    
    def get_success_url(self):
        return reverse_lazy('detalhes_os', kwargs={'pk': self.object.pk})


class EditarOSView(LoginRequiredMixin, UpdateView):
    """Editar ordem de serviço existente"""
    model = OrdemServico
    form_class = OrdemServicoForm
    template_name = 'main/cadastro_os.html'
    
    def get_queryset(self):
        # Garantir que o usuário só possa editar suas próprias OS
        return super().get_queryset().filter(user=self.request.user)
    
    def form_valid(self, form):
        # Define o cliente baseado no veículo selecionado
        veiculo = form.cleaned_data.get('veiculo')
        if veiculo:
            form.instance.cliente = veiculo.cliente
        
        # Salva o formulário
        response = super().form_valid(form)

        # Atualiza peças: remove existentes e cria novas com os dados do POST
        self.object.pecas.all().delete()
        nomes = self.request.POST.getlist('peca_nome')
        qtds = self.request.POST.getlist('peca_qtd')
        vals = self.request.POST.getlist('peca_valor')
        for nome, qtd, val in zip(nomes, qtds, vals):
            if nome.strip():
                try:
                    quantidade = int(qtd) if qtd else 1
                except Exception:
                    quantidade = 1
                try:
                    valor_unitario = Decimal(val.replace(',', '.')) if val else Decimal('0.00')
                except Exception:
                    valor_unitario = Decimal('0.00')
                Peca.objects.create(ordem=self.object, nome=nome.strip(), quantidade=quantidade, valor_unitario=valor_unitario)

        # Recalcula total
        self.object.save()

        # Adiciona mensagem de sucesso
        messages.success(self.request, f'OS #{self.object.id} atualizada com sucesso!')

        return response
    
    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        # Filtrar veículos apenas do usuário logado
        form.fields['veiculo'].queryset = Veiculo.objects.filter(user=self.request.user)
        return form
    
    def get_success_url(self):
        return reverse_lazy('detalhes_os', kwargs={'pk': self.object.pk})


class CadastroVeiculoView(LoginRequiredMixin, CreateView):
    """Criar novo veículo"""
    model = Veiculo
    form_class = VeiculoForm
    template_name = 'main/cadastro_veiculo.html'
    
    def dispatch(self, request, *args, **kwargs):
        if not Cliente.objects.filter(user=request.user).exists():
            return redirect('cadastro_cliente')
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        form.instance.user = self.request.user
        response = super().form_valid(form)
        messages.success(self.request, f'Veículo {self.object.modelo} ({self.object.placa}) criado com sucesso!')
        return response
    
    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        # Filtrar clientes apenas do usuário logado
        form.fields['cliente'].queryset = Cliente.objects.filter(user=self.request.user)
        return form
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.method == 'POST':
            context['selected_cliente'] = self.request.POST.get('cliente', '')
            context['selected_marca'] = self.request.POST.get('marca', '')
        else:
            context['selected_cliente'] = str(self.object.cliente_id) if getattr(self, 'object', None) and self.object else ''
            context['selected_marca'] = self.object.marca if getattr(self, 'object', None) and self.object else ''
        context['has_clients'] = Cliente.objects.filter(user=self.request.user).exists()
        return context
    
    def get_success_url(self):
        return reverse_lazy('lista_veiculos')


class EditarVeiculoView(LoginRequiredMixin, UpdateView):
    """Editar veículo existente"""
    model = Veiculo
    form_class = VeiculoForm
    template_name = 'main/cadastro_veiculo.html'
    
    def get_queryset(self):
        # Garantir que o usuário só possa editar seus próprios veículos
        return super().get_queryset().filter(user=self.request.user)
    
    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, f'Veículo {self.object.modelo} ({self.object.placa}) atualizado com sucesso!')
        return response
    
    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        # Filtrar clientes apenas do usuário logado
        form.fields['cliente'].queryset = Cliente.objects.filter(user=self.request.user)
        return form
    
    def get_success_url(self):
        return reverse_lazy('lista_veiculos')




class CadastroClienteView(LoginRequiredMixin, CreateView):
    """Criar novo cliente"""
    model = Cliente
    form_class = ClienteForm
    template_name = 'main/cadastro_cliente.html'
    
    def form_valid(self, form):
        form.instance.user = self.request.user
        response = super().form_valid(form)
        messages.success(self.request, f'Cliente {self.object.nome} criado com sucesso!')
        return response
    
    def get_success_url(self):
        return reverse_lazy('lista_clientes')


class EditarClienteView(LoginRequiredMixin, UpdateView):
    """Editar cliente existente"""
    model = Cliente
    form_class = ClienteForm
    template_name = 'main/cadastro_cliente.html'
    
    def get_queryset(self):
        # Garantir que o usuário só possa editar seus próprios clientes
        return super().get_queryset().filter(user=self.request.user)
    
    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, f'Cliente {self.object.nome} atualizado com sucesso!')
        return response
    
    def get_success_url(self):
        return reverse_lazy('lista_clientes')
    

def avancar_status_os(request, pk):
    """Avança o status da Ordem de Serviço para o próximo estágio"""
    if request.method == 'POST':
        os_obj = get_object_or_404(OrdemServico, pk=pk)
        
        # Define o próximo status
        status_atual = os_obj.status
        proximo_status = {
            'pendente': 'em_andamento',
            'em_andamento': 'aguardando_pecas',
            'aguardando_pecas': 'concluida',
            'concluida': 'concluida',  # Não avança mais
            'cancelada': 'cancelada',  # Não avança
        }.get(status_atual, status_atual)
        
        if proximo_status != status_atual:
            os_obj.status = proximo_status
            if proximo_status == 'concluida':
                from django.utils import timezone
                os_obj.data_conclusao = timezone.now()
                os_obj.data_saida = timezone.now()
            os_obj.save()
        
        return redirect('detalhes_os', pk=pk)


class LoginView(AuthLoginView):
    template_name = 'main/login.html'
    redirect_authenticated_user = True


class LogoutView(AuthLogoutView):
    next_page = 'login'
    logout_on_post = True


class MetricasView(LoginRequiredMixin, TemplateView):
    template_name = 'main/metricas.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        ordens_concluidas = OrdemServico.objects.filter(user=self.request.user, status='concluida')
        agora = timezone.localtime()

        context['total_ordens'] = OrdemServico.objects.filter(user=self.request.user).count()
        context['ordens_pendentes'] = OrdemServico.objects.filter(user=self.request.user, status='pendente').count()
        context['ordens_concluidas'] = ordens_concluidas.count()
        context['faturamento_total'] = ordens_concluidas.aggregate(total=Sum('valor_total'))['total'] or 0
        context['faturamento_mes'] = ordens_concluidas.filter(
            data_conclusao__year=agora.year,
            data_conclusao__month=agora.month
        ).aggregate(total=Sum('valor_total'))['total'] or 0
        context['faturamento_30_dias'] = ordens_concluidas.filter(
            data_conclusao__gte=agora - timezone.timedelta(days=30)
        ).aggregate(total=Sum('valor_total'))['total'] or 0
        return context


class FaturamentoView(LoginRequiredMixin, TemplateView):
    template_name = 'main/faturamento.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        ordens_concluidas = OrdemServico.objects.filter(
            user=self.request.user,
            status='concluida'
        ).order_by('-data_conclusao')
        agora = timezone.localtime()

        context['ordens_concluidas'] = ordens_concluidas
        context['total_faturamento'] = ordens_concluidas.aggregate(total=Sum('valor_total'))['total'] or 0
        context['media_ordem'] = ordens_concluidas.aggregate(avg=Avg('valor_total'))['avg'] or 0
        context['faturamento_30_dias'] = ordens_concluidas.filter(
            data_conclusao__gte=agora - timezone.timedelta(days=30)
        ).aggregate(total=Sum('valor_total'))['total'] or 0
        return context


class ContatoView(CreateView):
    model = Contato
    form_class = ContatoForm
    template_name = 'main/cadastro.html'
    success_url = reverse_lazy('contato')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['submitted'] = self.request.GET.get('submitted') == '1'
        return context

    def form_valid(self, form):
        response = super().form_valid(form)
        email_sender = EmailSender()
        email_sender.startserver()
        mensagem = f"""
        Nova Mensagem de Contato do Oficina OS
        Nome: {form.instance.nome}
        WhatsApp: {form.instance.whatsapp}
        Email: {form.instance.email}
        Mensagem: {form.instance.mensagem}"""
        subject = "Nova Mensagem de Contato"
        email_sender.sendMensage(subject, mensagem)
        email_sender.stopserver()
        return redirect(f"{reverse_lazy('contato')}?submitted=1")


class SuporteView(CreateView):
    model = Contato
    form_class = SupportForm
    template_name = 'main/suporte.html'
    success_url = reverse_lazy('suporte')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['submitted'] = self.request.GET.get('submitted') == '1'
        return context

    def form_valid(self, form):
        response = super().form_valid(form)
        email_sender = EmailSender()
        email_sender.startserver()
        mensagem = f"""
        Nova Solicitação de Suporte do Oficina OS
        Nome: {form.instance.nome}
        WhatsApp: {form.instance.whatsapp}
        Email: {form.instance.email}
        Mensagem: {form.instance.mensagem}"""
        subject = "Novo Pedido de Suporte"
        email_sender.sendMensage(subject, mensagem)
        email_sender.stopserver()
        return redirect(f"{reverse_lazy('suporte')}?submitted=1")

def gerar_link_rastreamento(request, pk):
    """Gera um link público de rastreamento para a OS"""
    os = get_object_or_404(OrdemServico, id=pk, user=request.user)
    token = os.gerar_access_token()
    return redirect(reverse_lazy('detalhes_os', args=[pk]) + f"?rastreamento_gerado=1&token={token}")


class RastreamentoOSPublicaView(DetailView):
    """View pública para rastreamento de OS sem autenticação"""
    model = OrdemServico
    template_name = 'main/rastreamento_publica.html'
    context_object_name = 'os'
    
    def get_object(self, queryset=None):
        token = self.kwargs.get('token')
        os = get_object_or_404(OrdemServico, access_token=token)
        return os


class DeletarClienteView(LoginRequiredMixin, DeleteView):
    """Deletar cliente e suas respectivas ordens de serviço"""
    model = Cliente
    template_name = 'main/confirmar_delecao.html'
    context_object_name = 'objeto'
    success_url = reverse_lazy('lista_clientes')
    
    def get_queryset(self):
        """Garantir que o usuário só possa deletar seus próprios clientes"""
        return super().get_queryset().filter(user=self.request.user)
    
    def form_valid(self, form):
        """Deletar cliente e suas ordens de serviço (CASCADE automático)"""
        cliente = self.get_object()
        nome_cliente = cliente.nome
        response = super().form_valid(form)
        messages.success(self.request, f'Cliente "{nome_cliente}" e suas ordens de serviço foram deletados com sucesso!')
        return response
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['tipo_objeto'] = 'Cliente'
        context['nome_objeto'] = self.object.nome
        context['ordens_count'] = self.object.ordens_servico.count()
        context['veiculos_count'] = self.object.veiculos.count()
        return context


class DeletarVeiculoView(LoginRequiredMixin, DeleteView):
    """Deletar veículo e suas respectivas ordens de serviço"""
    model = Veiculo
    template_name = 'main/confirmar_delecao.html'
    context_object_name = 'objeto'
    success_url = reverse_lazy('lista_veiculos')
    
    def get_queryset(self):
        """Garantir que o usuário só possa deletar seus próprios veículos"""
        return super().get_queryset().filter(user=self.request.user)
    
    def form_valid(self, form):
        """Deletar veículo e suas ordens de serviço (CASCADE automático)"""
        veiculo = self.get_object()
        descricao_veiculo = f"{veiculo.modelo} ({veiculo.placa})"
        response = super().form_valid(form)
        messages.success(self.request, f'Veículo "{descricao_veiculo}" e suas ordens de serviço foram deletados com sucesso!')
        return response
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['tipo_objeto'] = 'Veículo'
        context['nome_objeto'] = f"{self.object.modelo} ({self.object.placa})"
        context['ordens_count'] = self.object.ordens_servico.count()
        context['cliente_nome'] = self.object.cliente.nome
        return context
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['is_public'] = True
        return context