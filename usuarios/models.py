from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.utils import timezone


class UsuarioManager(BaseUserManager):
    use_in_migrations = True

    def _create_user(self, email, password, **extra_fields):
        if not email:
            raise ValueError('O e-mail é obrigatório.')

        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', False)
        extra_fields.setdefault('is_superuser', False)
        return self._create_user(email, password, **extra_fields)

    def create_superuser(self, email, password, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('tipo_conta', Usuario.TipoConta.PROPRIETARIO)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser precisa ter is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser precisa ter is_superuser=True.')

        return self._create_user(email, password, **extra_fields)


class Usuario(AbstractUser):
    class TipoConta(models.TextChoices):
        LOCATARIO = 'LOCATARIO', 'Locatário'
        PROPRIETARIO = 'PROPRIETARIO', 'Proprietário'

    username = None
    first_name = None
    last_name = None

    email = models.EmailField('email', unique=True)
    nome_completo = models.CharField('nome completo', max_length=255)
    cpf = models.CharField('CPF', max_length=14, blank=True)
    data_nascimento = models.DateField('data de nascimento', blank=True, null=True)
    telefone = models.CharField('telefone', max_length=20, blank=True)
    endereco_atual = models.CharField('endereço atual', max_length=255, blank=True)
    tipo_conta = models.CharField(
        'tipo de conta',
        max_length=20,
        choices=TipoConta.choices,
        default=TipoConta.LOCATARIO,
    )
    criado_em = models.DateTimeField(default=timezone.now, editable=False)
    atualizado_em = models.DateTimeField(auto_now=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['nome_completo']

    objects = UsuarioManager()

    class Meta:
        verbose_name = 'usuario'
        verbose_name_plural = 'usuarios'

    def __str__(self):
        return self.nome_completo or self.email

    @property
    def eh_proprietario(self):
        return self.tipo_conta == self.TipoConta.PROPRIETARIO

    @property
    def cadastro_contrato_completo(self):
        return all([
            self.nome_completo,
            self.email,
            self.cpf,
            self.data_nascimento,
            self.telefone,
            self.endereco_atual,
        ])
