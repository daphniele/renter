from django import forms

from .models import Imovel


INPUT_CLASS = (
    'w-full rounded-lg border border-outline-variant/50 bg-surface-container-lowest p-4 '
    'shadow-sm transition-all placeholder:text-outline focus:border-primary '
    'focus:ring-2 focus:ring-primary/20'
)
SELECT_CLASS = INPUT_CLASS
TEXTAREA_CLASS = INPUT_CLASS
CHECKBOX_CLASS = 'h-5 w-5 rounded border-outline-variant text-secondary focus:ring-secondary/30'


class ImovelForm(forms.ModelForm):
    class Meta:
        model = Imovel
        fields = [
            'titulo',
            'descricao',
            'tipo_imovel',
            'aluguel_mensal',
            'condominio',
            'iptu',
            'area_m2',
            'quartos',
            'suites',
            'banheiros',
            'vagas',
            'wifi',
            'academia',
            'piscina',
            'pet_friendly',
            'ar_condicionado',
            'mobiliado',
            'churrasqueira',
            'varanda',
            'endereco_completo',
            'bairro',
        ]
        labels = {
            'titulo': 'Titulo do imovel',
            'descricao': 'Descricao',
            'tipo_imovel': 'Tipo de imovel',
            'aluguel_mensal': 'Aluguel mensal (R$)',
            'condominio': 'Condominio (R$)',
            'iptu': 'IPTU (R$)',
            'area_m2': 'Area (m2)',
            'quartos': 'Quartos',
            'suites': 'Suites',
            'banheiros': 'Banheiros',
            'vagas': 'Vagas',
            'wifi': 'Wi-Fi',
            'academia': 'Academia',
            'piscina': 'Piscina',
            'pet_friendly': 'Pet Friendly',
            'ar_condicionado': 'Ar Condicionado',
            'mobiliado': 'Mobiliado',
            'churrasqueira': 'Churrasqueira',
            'varanda': 'Varanda',
            'endereco_completo': 'Endereco completo',
            'bairro': 'Bairro',
        }
        widgets = {
            'titulo': forms.TextInput(
                attrs={
                    'class': INPUT_CLASS,
                    'placeholder': 'Ex: Apartamento moderno no centro com vista para o parque',
                }
            ),
            'descricao': forms.Textarea(
                attrs={
                    'class': TEXTAREA_CLASS,
                    'rows': 4,
                    'placeholder': 'Descreva os diferenciais, acabamentos e arredores...',
                }
            ),
            'tipo_imovel': forms.Select(attrs={'class': SELECT_CLASS}),
            'aluguel_mensal': forms.NumberInput(attrs={'class': INPUT_CLASS, 'placeholder': '0,00', 'min': '0', 'step': '0.01'}),
            'condominio': forms.NumberInput(attrs={'class': INPUT_CLASS, 'placeholder': '0,00', 'min': '0', 'step': '0.01'}),
            'iptu': forms.NumberInput(attrs={'class': INPUT_CLASS, 'placeholder': '0,00', 'min': '0', 'step': '0.01'}),
            'area_m2': forms.NumberInput(attrs={'class': INPUT_CLASS, 'min': '0'}),
            'quartos': forms.NumberInput(attrs={'class': INPUT_CLASS, 'min': '0'}),
            'suites': forms.NumberInput(attrs={'class': INPUT_CLASS, 'min': '0'}),
            'banheiros': forms.NumberInput(attrs={'class': INPUT_CLASS, 'min': '0'}),
            'vagas': forms.NumberInput(attrs={'class': INPUT_CLASS, 'min': '0'}),
            'wifi': forms.CheckboxInput(attrs={'class': CHECKBOX_CLASS}),
            'academia': forms.CheckboxInput(attrs={'class': CHECKBOX_CLASS}),
            'piscina': forms.CheckboxInput(attrs={'class': CHECKBOX_CLASS}),
            'pet_friendly': forms.CheckboxInput(attrs={'class': CHECKBOX_CLASS}),
            'ar_condicionado': forms.CheckboxInput(attrs={'class': CHECKBOX_CLASS}),
            'mobiliado': forms.CheckboxInput(attrs={'class': CHECKBOX_CLASS}),
            'churrasqueira': forms.CheckboxInput(attrs={'class': CHECKBOX_CLASS}),
            'varanda': forms.CheckboxInput(attrs={'class': CHECKBOX_CLASS}),
            'endereco_completo': forms.TextInput(
                attrs={'class': INPUT_CLASS, 'placeholder': 'Rua, numero, complemento'}
            ),
            'bairro': forms.Select(attrs={'class': SELECT_CLASS}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['condominio'].required = False
        self.fields['iptu'].required = False
        self.fields['suites'].required = False
        self.fields['vagas'].required = False
