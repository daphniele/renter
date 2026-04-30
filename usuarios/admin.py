from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Usuario


@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    ordering = ('email',)
    list_display = ('email', 'nome_completo', 'tipo_conta', 'is_staff', 'is_active')
    search_fields = ('email', 'nome_completo')

    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Informacoes pessoais', {'fields': ('nome_completo', 'tipo_conta')}),
        ('Permissoes', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Datas importantes', {'fields': ('last_login', 'date_joined', 'criado_em', 'atualizado_em')}),
    )
    add_fieldsets = (
        (
            None,
            {
                'classes': ('wide',),
                'fields': ('email', 'nome_completo', 'tipo_conta', 'password1', 'password2', 'is_staff', 'is_active'),
            },
        ),
    )
    readonly_fields = ('criado_em', 'atualizado_em')
