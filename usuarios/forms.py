from django import forms
from django.contrib.auth import authenticate, password_validation
from django.core.exceptions import ValidationError
from django.utils import timezone

from .models import Usuario


INPUT_CLASS = (
    'w-full rounded-[1.15rem] border border-outline-variant/60 bg-white px-4 py-4 '
    'text-sm font-medium text-on-surface shadow-[0_12px_30px_rgba(0,35,111,0.06)] transition-all '
    'placeholder:text-outline focus:border-primary focus:ring-4 focus:ring-primary/10'
)

SELECT_CLASS = INPUT_CLASS
CHECKBOX_CLASS = 'h-5 w-5 rounded border-outline-variant text-primary focus:ring-primary/30'


class CadastroForm(forms.ModelForm):
    password1 = forms.CharField(
        label='Senha',
        strip=False,
        widget=forms.PasswordInput(attrs={'class': INPUT_CLASS, 'placeholder': 'Crie uma senha segura'}),
    )
    password2 = forms.CharField(
        label='Confirmação da senha',
        strip=False,
        widget=forms.PasswordInput(attrs={'class': INPUT_CLASS, 'placeholder': 'Repita a senha'}),
    )
    aceite_termos = forms.BooleanField(
        label='Li e concordo com os termos de uso e a política de privacidade.',
        error_messages={'required': 'Você precisa aceitar os termos para continuar.'},
        widget=forms.CheckboxInput(attrs={'class': CHECKBOX_CLASS}),
    )

    class Meta:
        model = Usuario
        fields = ['nome_completo', 'email', 'tipo_conta']
        widgets = {
            'nome_completo': forms.TextInput(attrs={'class': INPUT_CLASS, 'placeholder': 'Seu nome completo'}),
            'email': forms.EmailInput(attrs={'class': INPUT_CLASS, 'placeholder': 'seu.email@exemplo.com'}),
            'tipo_conta': forms.Select(attrs={'class': SELECT_CLASS}),
        }
        labels = {
            'nome_completo': 'Nome completo',
            'email': 'E-mail',
            'tipo_conta': 'Quero entrar como',
        }

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        if Usuario.objects.filter(email__iexact=email).exists():
            raise ValidationError('Já existe uma conta cadastrada com este e-mail.')
        return email

    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get('password1')
        password2 = cleaned_data.get('password2')

        if password1 and password2 and password1 != password2:
            self.add_error('password2', 'As senhas informadas não coincidem.')

        if password1:
            try:
                password_validation.validate_password(password1, self.instance)
            except ValidationError as error:
                self.add_error('password1', error)

        return cleaned_data

    def save(self, commit=True):
        usuario = super().save(commit=False)
        usuario.email = self.cleaned_data['email']
        usuario.set_password(self.cleaned_data['password1'])
        if commit:
            usuario.save()
        return usuario


class LoginForm(forms.Form):
    email = forms.EmailField(
        label='E-mail',
        widget=forms.EmailInput(attrs={'class': INPUT_CLASS, 'placeholder': 'seu.email@exemplo.com', 'autofocus': True}),
    )
    password = forms.CharField(
        label='Senha',
        strip=False,
        widget=forms.PasswordInput(attrs={'class': INPUT_CLASS, 'placeholder': 'Digite sua senha'}),
    )

    error_messages = {
        'invalid_login': 'E-mail ou senha inválidos.',
        'inactive': 'Esta conta está inativa no momento.',
    }

    def __init__(self, *args, **kwargs):
        self.request = kwargs.pop('request', None)
        self.user_cache = None
        super().__init__(*args, **kwargs)

    def clean(self):
        cleaned_data = super().clean()
        email = cleaned_data.get('email')
        password = cleaned_data.get('password')

        if email and password:
            self.user_cache = authenticate(self.request, email=email.strip().lower(), password=password)
            if self.user_cache is None:
                raise ValidationError(self.error_messages['invalid_login'])
            if not self.user_cache.is_active:
                raise ValidationError(self.error_messages['inactive'])

        return cleaned_data

    def get_user(self):
        return self.user_cache


class DadosPessoaisForm(forms.ModelForm):
    class Meta:
        model = Usuario
        fields = ['nome_completo', 'email', 'cpf', 'data_nascimento', 'telefone', 'endereco_atual']
        widgets = {
            'nome_completo': forms.TextInput(attrs={'class': INPUT_CLASS, 'placeholder': 'Seu nome completo'}),
            'email': forms.EmailInput(attrs={'class': INPUT_CLASS, 'placeholder': 'seu.email@exemplo.com'}),
            'cpf': forms.TextInput(attrs={'class': INPUT_CLASS, 'placeholder': '000.000.000-00'}),
            'data_nascimento': forms.DateInput(attrs={'class': INPUT_CLASS, 'type': 'date'}, format='%Y-%m-%d'),
            'telefone': forms.TextInput(attrs={'class': INPUT_CLASS, 'placeholder': '(00) 00000-0000'}),
            'endereco_atual': forms.TextInput(attrs={'class': INPUT_CLASS, 'placeholder': 'Rua, número, bairro, cidade'}),
        }
        labels = {
            'nome_completo': 'Nome completo',
            'email': 'E-mail',
            'cpf': 'CPF',
            'data_nascimento': 'Data de nascimento',
            'telefone': 'Telefone',
            'endereco_atual': 'Endereço atual',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['data_nascimento'].input_formats = ['%Y-%m-%d']

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        email_em_uso = (
            Usuario.objects
            .filter(email__iexact=email)
            .exclude(pk=self.instance.pk)
            .exists()
        )
        if email_em_uso:
            raise ValidationError('Já existe outra conta cadastrada com este e-mail.')
        return email

    def clean_cpf(self):
        cpf = self.cleaned_data.get('cpf', '').strip()
        digitos = ''.join(caractere for caractere in cpf if caractere.isdigit())
        if cpf and len(digitos) != 11:
            raise ValidationError('Informe um CPF com 11 dígitos.')
        return cpf

    def clean_data_nascimento(self):
        data_nascimento = self.cleaned_data.get('data_nascimento')
        if data_nascimento and data_nascimento > timezone.localdate():
            raise ValidationError('A data de nascimento não pode ser futura.')
        return data_nascimento

    def clean_telefone(self):
        telefone = self.cleaned_data.get('telefone', '').strip()
        digitos = ''.join(caractere for caractere in telefone if caractere.isdigit())
        if telefone and len(digitos) < 10:
            raise ValidationError('Informe um telefone com DDD.')
        return telefone
