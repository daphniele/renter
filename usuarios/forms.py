from django import forms
from django.contrib.auth import authenticate, password_validation
from django.core.exceptions import ValidationError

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
        label='Confirmacao da senha',
        strip=False,
        widget=forms.PasswordInput(attrs={'class': INPUT_CLASS, 'placeholder': 'Repita a senha'}),
    )
    aceite_termos = forms.BooleanField(
        label='Li e concordo com os termos de uso e a politica de privacidade.',
        error_messages={'required': 'Voce precisa aceitar os termos para continuar.'},
        widget=forms.CheckboxInput(attrs={'class': CHECKBOX_CLASS}),
    )

    class Meta:
        model = Usuario
        fields = ['nome_completo', 'email', 'tipo_conta']
        widgets = {
            'nome_completo': forms.TextInput(attrs={'class': INPUT_CLASS, 'placeholder': 'Seu nome completo'}),
            'email': forms.EmailInput(attrs={'class': INPUT_CLASS, 'placeholder': 'voce@exemplo.com'}),
            'tipo_conta': forms.Select(attrs={'class': SELECT_CLASS}),
        }
        labels = {
            'nome_completo': 'Nome completo',
            'email': 'Email',
            'tipo_conta': 'Quero entrar como',
        }

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        if Usuario.objects.filter(email__iexact=email).exists():
            raise ValidationError('Ja existe uma conta cadastrada com este email.')
        return email

    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get('password1')
        password2 = cleaned_data.get('password2')

        if password1 and password2 and password1 != password2:
            self.add_error('password2', 'As senhas informadas nao coincidem.')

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
        label='Email',
        widget=forms.EmailInput(attrs={'class': INPUT_CLASS, 'placeholder': 'voce@exemplo.com', 'autofocus': True}),
    )
    password = forms.CharField(
        label='Senha',
        strip=False,
        widget=forms.PasswordInput(attrs={'class': INPUT_CLASS, 'placeholder': 'Digite sua senha'}),
    )

    error_messages = {
        'invalid_login': 'Email ou senha invalidos.',
        'inactive': 'Esta conta esta inativa no momento.',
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
