from django import forms

from imoveis.models import Imovel


SEARCH_INPUT_CLASS = (
    'w-full bg-transparent border-none p-0 text-sm font-semibold '
    'placeholder:text-outline/50 focus:ring-0'
)


class BuscaImovelForm(forms.Form):
    bairro = forms.ChoiceField(
        required=False,
        choices=[('', 'Selecione o Bairro')] + list(Imovel.Bairro.choices),
        widget=forms.Select(attrs={'class': SEARCH_INPUT_CLASS}),
    )
    tipo_imovel = forms.ChoiceField(
        required=False,
        choices=[('', 'Todos os tipos')] + list(Imovel.TipoImovel.choices),
        widget=forms.Select(attrs={'class': SEARCH_INPUT_CLASS}),
    )
    preco_max = forms.DecimalField(
        required=False,
        min_value=0,
        decimal_places=2,
        max_digits=10,
        widget=forms.NumberInput(
            attrs={
                'class': SEARCH_INPUT_CLASS,
                'placeholder': 'Ate R$ 10.000',
                'min': '0',
                'step': '0.01',
            }
        ),
    )
    quartos_min = forms.IntegerField(
        required=False,
        min_value=0,
        widget=forms.NumberInput(
            attrs={
                'class': SEARCH_INPUT_CLASS,
                'placeholder': 'Minimo de quartos',
                'min': '0',
            }
        ),
    )
