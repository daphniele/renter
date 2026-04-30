from django.contrib import admin

from .models import Imovel


@admin.register(Imovel)
class ImovelAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'proprietario', 'tipo_imovel', 'bairro', 'aluguel_mensal', 'criado_em')
    list_filter = ('tipo_imovel', 'bairro', 'criado_em')
    search_fields = ('titulo', 'descricao', 'endereco_completo', 'proprietario__nome_completo', 'proprietario__email')
