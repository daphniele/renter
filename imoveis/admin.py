from django.contrib import admin

from .models import Imovel, ImovelFoto, InteresseImovel


class ImovelFotoInline(admin.TabularInline):
    model = ImovelFoto
    extra = 0


class InteresseImovelInline(admin.TabularInline):
    model = InteresseImovel
    extra = 0
    readonly_fields = ('locatario', 'mensagem', 'criado_em', 'atualizado_em')


@admin.register(Imovel)
class ImovelAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'proprietario', 'tipo_imovel', 'bairro', 'aluguel_mensal', 'criado_em')
    list_filter = ('tipo_imovel', 'bairro', 'criado_em')
    search_fields = ('titulo', 'descricao', 'endereco_completo', 'proprietario__nome_completo', 'proprietario__email')
    inlines = [ImovelFotoInline, InteresseImovelInline]


@admin.register(InteresseImovel)
class InteresseImovelAdmin(admin.ModelAdmin):
    list_display = ('imovel', 'locatario', 'criado_em')
    search_fields = ('imovel__titulo', 'locatario__nome_completo', 'locatario__email')
