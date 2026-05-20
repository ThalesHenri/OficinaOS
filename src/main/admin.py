from django.contrib import admin
from .models import Cliente, Veiculo, OrdemServico, Contato, Peca

@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ('nome', 'whatsapp', 'telefone', 'ativo', 'data_cadastro')
    list_filter = ('ativo', 'data_cadastro')
    search_fields = ('nome', 'whatsapp', 'telefone', 'email')
    readonly_fields = ('data_cadastro',)
    fieldsets = (
        ('Informações Principais', {
            'fields': ('nome', 'ativo')
        }),
        ('Contato', {
            'fields': ('whatsapp', 'telefone', 'email')
        }),
        ('Dados Internos', {
            'fields': ('data_cadastro',),
            'classes': ('collapse',)
        }),
    )

@admin.register(Veiculo)
class VeiculoAdmin(admin.ModelAdmin):
    list_display = ('placa', 'modelo', 'marca', 'ano', 'cliente', 'data_cadastro')
    list_filter = ('marca', 'ano', 'data_cadastro')
    search_fields = ('placa', 'modelo', 'cliente__nome')
    readonly_fields = ('data_cadastro',)
    fieldsets = (
        ('Informações do Veículo', {
            'fields': ('cliente', 'placa', 'marca', 'modelo', 'ano', 'cor')
        }),
        ('Dados Técnicos', {
            'fields': ('quilometragem', 'observacoes')
        }),
        ('Histórico', {
            'fields': ('data_cadastro',),
            'classes': ('collapse',)
        }),
    )

@admin.register(OrdemServico)
class OrdemServicoAdmin(admin.ModelAdmin):
    list_display = ('id', 'veiculo', 'cliente', 'status', 'prioridade', 'data_entrada', 'valor_total')
    list_filter = ('status', 'prioridade', 'data_entrada', 'data_conclusao')
    search_fields = ('veiculo__placa', 'cliente__nome', 'problema_relatado')
    readonly_fields = ('data_entrada', 'cliente')
    date_hierarchy = 'data_entrada'
    
    fieldsets = (
        ('Informações Básicas', {
            'fields': ('veiculo', 'cliente', 'status', 'prioridade')
        }),
        ('Problema e Trabalho', {
            'fields': ('problema_relatado', 'descricao_trabalho')
        }),
        ('Datas', {
            'fields': ('data_entrada', 'data_saida', 'data_conclusao')
        }),
        ('Financeiro', {
            'fields': ('valor_total',)
        }),
        ('Observações', {
            'fields': ('observacoes',),
            'classes': ('collapse',)
        }),
    )
    class PecaInline(admin.TabularInline):
        model = Peca
        extra = 0
        fields = ('nome', 'quantidade', 'valor_unitario')

    inlines = [PecaInline]
    
    def save_model(self, request, obj, form, change):
        if not change:  # Se for criação
            obj.cliente = obj.veiculo.cliente
        super().save_model(request, obj, form, change)


@admin.register(Contato)
class ContatoAdmin(admin.ModelAdmin):
    list_display = ('nome', 'email', 'whatsapp', 'data_envio')
    search_fields = ('nome', 'email', 'whatsapp', 'mensagem')
    readonly_fields = ('data_envio',)
    list_filter = ('data_envio',)
