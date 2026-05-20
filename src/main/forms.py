from django import forms
from .models import OrdemServico, Veiculo, Cliente, Contato


class OrdemServicoForm(forms.ModelForm):
    """Formulário para criar/editar Ordem de Serviço"""
    class Meta:
        model = OrdemServico
        fields = ['veiculo', 'problema_relatado', 'status', 'prioridade', 
             'descricao_trabalho', 'mao_de_obra', 'observacoes']
        widgets = {
            'veiculo': forms.Select(attrs={
                'class': 'w-full px-4 py-3 rounded-xl border border-slate-200'
            }),
            'problema_relatado': forms.Textarea(attrs={
                'class': 'w-full px-4 py-3 rounded-xl border border-slate-200 resize-none h-24',
                'maxlength': '500',
                'placeholder': 'Descreva o problema do veículo...'
            }),
            'status': forms.Select(attrs={
                'class': 'w-full px-4 py-3 rounded-xl border border-slate-200'
            }),
            'prioridade': forms.Select(attrs={
                'class': 'w-full px-4 py-3 rounded-xl border border-slate-200'
            }),
            'descricao_trabalho': forms.Textarea(attrs={
                'class': 'w-full px-4 py-3 rounded-xl border border-slate-200 resize-none h-24',
                'maxlength': '1000',
                'placeholder': 'Descreva o trabalho a ser realizado...'
            }),
            'mao_de_obra': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-3 rounded-xl border border-slate-200',
                'step': '0.01',
                'min': '0',
                'placeholder': '0.00'
            }),
            'observacoes': forms.Textarea(attrs={
                'class': 'w-full px-4 py-3 rounded-xl border border-slate-200 resize-none h-20',
                'maxlength': '500',
                'placeholder': 'Notas adicionais...'
            }),
        }
    
    def clean(self):
        cleaned_data = super().clean()
        status = cleaned_data.get('status')
        veiculo = cleaned_data.get('veiculo')
        
        if not veiculo:
            raise forms.ValidationError('Selecione um veículo válido.')
        
        return cleaned_data


class VeiculoForm(forms.ModelForm):
    """Formulário para criar/editar Veículo"""
    class Meta:
        model = Veiculo
        fields = ['cliente', 'placa', 'marca', 'modelo', 'ano', 'cor', 
                 'quilometragem', 'observacoes']
        widgets = {
            'cliente': forms.Select(attrs={
                'class': 'w-full px-4 py-3 rounded-xl border border-slate-200'
            }),
            'placa': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 rounded-xl border border-slate-200 font-mono font-bold uppercase',
                'maxlength': '10',
                'placeholder': 'ABC1234'
            }),
            'marca': forms.Select(attrs={
                'class': 'w-full px-4 py-3 rounded-xl border border-slate-200'
            }),
            'modelo': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 rounded-xl border border-slate-200',
                'maxlength': '100',
                'placeholder': 'ex: Onix, Argo...'
            }),
            'ano': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-3 rounded-xl border border-slate-200',
                'min': '1990',
                'max': '2099',
                'placeholder': '2023'
            }),
            'cor': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 rounded-xl border border-slate-200',
                'maxlength': '50',
                'placeholder': 'Branco, Preto...'
            }),
            'quilometragem': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-3 rounded-xl border border-slate-200',
                'min': '0',
                'step': '100',
                'placeholder': '0'
            }),
            'observacoes': forms.Textarea(attrs={
                'class': 'w-full px-4 py-3 rounded-xl border border-slate-200 resize-none h-20',
                'maxlength': '500',
                'placeholder': 'Características especiais...'
            }),
        }


class ClienteForm(forms.ModelForm):
    """Formulário para criar/editar Cliente"""
    class Meta:
        model = Cliente
        fields = ['nome', 'whatsapp', 'telefone', 'email', 'ativo']
        widgets = {
            'nome': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 rounded-xl border border-slate-200',
                'maxlength': '200',
                'placeholder': 'João Silva'
            }),
            'whatsapp': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 rounded-xl border border-slate-200',
                'maxlength': '20',
                'placeholder': '(11) 99999-9999'
            }),
            'telefone': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 rounded-xl border border-slate-200',
                'maxlength': '20',
                'placeholder': '(11) 3000-0000'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'w-full px-4 py-3 rounded-xl border border-slate-200',
                'maxlength': '254',
                'placeholder': 'joao@email.com'
            }),
            'ativo': forms.CheckboxInput(attrs={
                'class': 'w-5 h-5 rounded border-slate-300 text-blue-600'
            }),
        }

class ContatoForm(forms.ModelForm):
    """Formulário para solicitações de contato."""

    class Meta:
        model = Contato
        fields = ['nome', 'whatsapp', 'email', 'mensagem']
        widgets = {
            'nome': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 rounded-xl border border-slate-200 bg-white text-slate-900',
                'maxlength': '200',
                'placeholder': 'Nome completo'
            }),
            'whatsapp': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 rounded-xl border border-slate-200 bg-white text-slate-900',
                'maxlength': '20',
                'placeholder': '(11) 99999-9999'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'w-full px-4 py-3 rounded-xl border border-slate-200 bg-white text-slate-900',
                'maxlength': '254',
                'placeholder': 'joao@email.com'
            }),
            'mensagem': forms.Textarea(attrs={
                'class': 'w-full px-4 py-3 rounded-xl border border-slate-200 bg-white text-slate-900 resize-none h-32',
                'maxlength': '800',
                'placeholder': 'Deixe sua mensagem e nós entraremos em contato.'
            }),
        }


class SupportForm(forms.ModelForm):
    """Formulário para solicitações de suporte."""
    class Meta:
        model = Contato
        fields = ['nome', 'whatsapp', 'email', 'mensagem']
        widgets = {
            'nome': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 rounded-xl border border-slate-200 bg-white text-slate-900',
                'maxlength': '200',
                'placeholder': 'Nome completo'
            }),
            'whatsapp': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 rounded-xl border border-slate-200 bg-white text-slate-900',
                'maxlength': '20',
                'placeholder': '(11) 99999-9999'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'w-full px-4 py-3 rounded-xl border border-slate-200 bg-white text-slate-900',
                'maxlength': '254',
                'placeholder': 'joao@email.com'
            }),
            'mensagem': forms.Textarea(attrs={
                'class': 'w-full px-4 py-3 rounded-xl border border-slate-200 bg-white text-slate-900 resize-none h-32',
                'maxlength': '800',
                'placeholder': 'Descreva seu problema ou dúvida aqui.'
            }),
        }
