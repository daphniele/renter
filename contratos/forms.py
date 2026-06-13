from django import forms

from .models import ContratoLocacao


class ContratoLocacaoForm(forms.ModelForm):
    inline_class = (
        'min-h-11 rounded-lg border border-outline-variant/70 bg-white px-3 py-2 '
        'text-sm font-semibold shadow-sm transition focus:border-primary focus:ring-4 focus:ring-primary/10'
    )
    box_class = (
        'w-full rounded-lg border border-outline-variant/70 bg-white px-4 py-3 text-sm font-semibold '
        'shadow-sm transition focus:border-primary focus:ring-4 focus:ring-primary/10'
    )

    def __init__(self, *args, **kwargs):
        disabled = kwargs.pop('disabled', False)
        super().__init__(*args, **kwargs)
        inline_fields = {
            'data_inicio',
            'data_fim',
            'valor_aluguel',
            'dia_vencimento',
            'multa_atraso_percentual',
            'juros_dia_percentual',
            'tipo_garantia',
            'frequencia_reajuste_meses',
            'indice_reajuste',
        }

        for name, field in self.fields.items():
            css_class = self.inline_class if name in inline_fields else self.box_class
            field.widget.attrs['class'] = css_class
            field.disabled = disabled

        self.fields['valor_aluguel'].widget.attrs['class'] += ' w-36 text-lg font-bold'
        self.fields['multa_atraso_percentual'].widget.attrs['class'] += ' w-16'
        self.fields['juros_dia_percentual'].widget.attrs['class'] += ' w-20'
        self.fields['frequencia_reajuste_meses'].widget.attrs['class'] += ' w-16'
        self.fields['observacoes'].widget.attrs['class'] = (
            'w-full rounded-lg border border-outline-variant/70 bg-white p-4 text-sm font-medium shadow-sm '
            'transition focus:border-primary focus:ring-4 focus:ring-primary/10'
        )

    class Meta:
        model = ContratoLocacao
        fields = [
            'data_inicio',
            'data_fim',
            'valor_aluguel',
            'valor_condominio',
            'valor_iptu',
            'dia_vencimento',
            'multa_atraso_percentual',
            'juros_dia_percentual',
            'tipo_garantia',
            'valor_caucao',
            'frequencia_reajuste_meses',
            'indice_reajuste',
            'observacoes',
        ]
        widgets = {
            'data_inicio': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            'data_fim': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            'observacoes': forms.Textarea(attrs={
                'rows': 5,
                'placeholder': 'Descreva o estado das paredes, pisos, instalações elétricas e hidráulicas...',
            }),
        }
