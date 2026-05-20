from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User
import uuid
from decimal import Decimal


class Cliente(models.Model):
    """Modelo para Clientes da Oficina"""
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    nome = models.CharField(max_length=200)
    whatsapp = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    telefone = models.CharField(max_length=20, blank=True)
    data_cadastro = models.DateTimeField(auto_now_add=True)
    ativo = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['-data_cadastro']
        verbose_name = 'Cliente'
        verbose_name_plural = 'Clientes'
    
    def __str__(self):
        return self.nome


class Contato(models.Model):
    """Formulário de contato para planos da oficina."""
    nome = models.CharField(max_length=200)
    whatsapp = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    mensagem = models.TextField(blank=True)
    data_envio = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-data_envio']
        verbose_name = 'Contato'
        verbose_name_plural = 'Contatos'

    def __str__(self):
        return f"{self.nome} - {self.email or self.whatsapp or 'Sem contato'}"


class Veiculo(models.Model):
    """Modelo para Veículos"""
    MARCA_CHOICES = [
        ('chevrolet', 'Chevrolet'),
        ('fiat', 'Fiat'),
        ('ford', 'Ford'),
        ('volkswagen', 'Volkswagen'),
        ('renault', 'Renault'),
        ('hyundai', 'Hyundai'),
        ('toyota', 'Toyota'),
        ('nissan', 'Nissan'),
        ('bmw', 'BMW'),
        ('honda', 'Honda'),
        ('outros', 'Outros'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name='veiculos')
    placa = models.CharField(max_length=10, unique=True)
    marca = models.CharField(max_length=50, choices=MARCA_CHOICES)
    modelo = models.CharField(max_length=100)
    ano = models.IntegerField()
    cor = models.CharField(max_length=50, blank=True)
    quilometragem = models.IntegerField(default=0)
    data_cadastro = models.DateTimeField(auto_now_add=True)
    observacoes = models.TextField(blank=True)
    
    class Meta:
        ordering = ['-data_cadastro']
        verbose_name = 'Veículo'
        verbose_name_plural = 'Veículos'
    
    def __str__(self):
        return f"{self.modelo} - {self.placa}"


class OrdemServico(models.Model):
    """Modelo para Ordens de Serviço"""
    STATUS_CHOICES = [
        ('pendente', 'Pendente'),
        ('em_andamento', 'Em Andamento'),
        ('aguardando_pecas', 'Aguardando Peças'),
        ('concluida', 'Concluída'),
        ('cancelada', 'Cancelada'),
    ]
    
    PRIORIDADE_CHOICES = [
        ('baixa', 'Baixa'),
        ('media', 'Média'),
        ('alta', 'Alta'),
        ('urgente', 'Urgente'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    veiculo = models.ForeignKey(Veiculo, on_delete=models.CASCADE, related_name='ordens_servico')
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name='ordens_servico')
    problema_relatado = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pendente')
    prioridade = models.CharField(max_length=10, choices=PRIORIDADE_CHOICES, default='media')
    data_entrada = models.DateTimeField(auto_now_add=True)
    data_saida = models.DateTimeField(null=True, blank=True)
    data_conclusao = models.DateTimeField(null=True, blank=True)
    descricao_trabalho = models.TextField(blank=True)
    mao_de_obra = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    valor_total = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    observacoes = models.TextField(blank=True)
    access_token = models.CharField(max_length=36, unique=True, null=True, blank=True, help_text="Token para acesso público da OS")

    
    class Meta:
        ordering = ['-data_entrada']
        verbose_name = 'Ordem de Serviço'
        verbose_name_plural = 'Ordens de Serviço'
    
    
    def __str__(self):
        return f"OS #{self.id} - {self.veiculo.placa}"
    
    def gerar_access_token(self):
        """Gera um novo token de acesso único para a OS"""
        if not self.access_token:
            self.access_token = str(uuid.uuid4())
            self.save()
        return self.access_token
    
    def save(self, *args, **kwargs):
        # Auto-sync cliente quando veiculo muda
        if self.veiculo and self.veiculo.cliente != self.cliente:
            self.cliente = self.veiculo.cliente
        # Primeiro salva para garantir que self.id exista
        super().save(*args, **kwargs)
        # Recalcula o valor_total com base na mão de obra e nas peças relacionadas
        total_pecas = Decimal('0.00')
        try:
            for p in self.pecas.all():
                total_pecas += (p.valor_unitario or Decimal('0.00')) * (p.quantidade or 0)
        except Exception:
            total_pecas = Decimal('0.00')

        novo_total = (self.mao_de_obra or Decimal('0.00')) + total_pecas
        if self.valor_total != novo_total:
            self.valor_total = novo_total
            # Evita loop recursivo: salva apenas se mudou
            super().save(update_fields=['valor_total'])



class Peca(models.Model):
    """Peças usadas em uma Ordem de Serviço"""
    ordem = models.ForeignKey(OrdemServico, on_delete=models.CASCADE, related_name='pecas')
    nome = models.CharField(max_length=250)
    quantidade = models.IntegerField(default=1)
    valor_unitario = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))

    class Meta:
        verbose_name = 'Peça'
        verbose_name_plural = 'Peças'

    def __str__(self):
        return f"{self.nome} x{self.quantidade} - R${self.valor_unitario}"

    @property
    def valor_total(self):
        return (self.valor_unitario or Decimal('0.00')) * (self.quantidade or 0)

