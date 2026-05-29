from django.contrib import admin

from .models import Conversa, Mensagem, MensagemArquivo, MensagemLeitura


class MensagemInline(admin.TabularInline):
    model = Mensagem
    extra = 0
    readonly_fields = ('criada_em',)


@admin.register(Conversa)
class ConversaAdmin(admin.ModelAdmin):
    list_display = ('imovel', 'locatario', 'proprietario', 'status', 'ultima_mensagem_em', 'criada_em')
    list_filter = ('status', 'criada_em')
    search_fields = ('imovel__titulo', 'locatario__email', 'proprietario__email')
    inlines = [MensagemInline]


@admin.register(Mensagem)
class MensagemAdmin(admin.ModelAdmin):
    list_display = ('conversa', 'remetente', 'tipo', 'criada_em')
    list_filter = ('tipo', 'criada_em')
    search_fields = ('texto', 'remetente__email')


admin.site.register(MensagemArquivo)
admin.site.register(MensagemLeitura)
