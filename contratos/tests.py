from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from chat.models import Conversa, Mensagem
from imoveis.models import Imovel

from .models import ContratoLocacao


class ContratoPorConversaTests(TestCase):
    def setUp(self):
        self.UserModel = get_user_model()
        self.proprietario = self.UserModel.objects.create_user(
            email='proprietario@example.com',
            password='SenhaForte123!',
            nome_completo='Paula Proprietaria',
            tipo_conta=self.UserModel.TipoConta.PROPRIETARIO,
            cpf='111.111.111-11',
            data_nascimento='1985-01-10',
            telefone='(91) 99999-1111',
            endereco_atual='Rua do Proprietario, 100',
        )
        self.locatario = self.UserModel.objects.create_user(
            email='locatario@example.com',
            password='SenhaForte123!',
            nome_completo='Lucas Locatario',
            cpf='222.222.222-22',
            data_nascimento='1992-05-20',
            telefone='(91) 99999-2222',
            endereco_atual='Rua do Locatario, 200',
        )
        self.imovel = Imovel.objects.create(
            proprietario=self.proprietario,
            titulo='Apartamento central',
            descricao='Apartamento amplo perto do centro.',
            tipo_imovel=Imovel.TipoImovel.APARTAMENTO,
            aluguel_mensal='2500.00',
            condominio='450.00',
            iptu='120.00',
            area_m2=80,
            quartos=2,
            banheiros=1,
            endereco_completo='Rua das Flores, 123',
            bairro=Imovel.Bairro.CENTRO,
        )
        self.conversa = Conversa.objects.create(
            imovel=self.imovel,
            proprietario=self.proprietario,
            locatario=self.locatario,
        )

    def _criar_rascunho(self):
        self.client.force_login(self.proprietario)
        self.client.get(reverse('contratos:iniciar_por_conversa', args=[self.conversa.id]))
        return ContratoLocacao.objects.get()

    def _dados_form(self, contrato):
        return {
            'data_inicio': contrato.data_inicio.isoformat(),
            'data_fim': contrato.data_fim.isoformat(),
            'valor_aluguel': str(contrato.valor_aluguel),
            'valor_condominio': str(contrato.valor_condominio or ''),
            'valor_iptu': str(contrato.valor_iptu or ''),
            'dia_vencimento': str(contrato.dia_vencimento),
            'multa_atraso_percentual': str(contrato.multa_atraso_percentual),
            'juros_dia_percentual': str(contrato.juros_dia_percentual),
            'tipo_garantia': contrato.tipo_garantia,
            'valor_caucao': str(contrato.valor_caucao or ''),
            'frequencia_reajuste_meses': str(contrato.frequencia_reajuste_meses),
            'indice_reajuste': contrato.indice_reajuste,
            'observacoes': contrato.observacoes,
        }

    def _criar_contrato_ativo(self):
        contrato = self._criar_rascunho()
        contrato.status = ContratoLocacao.StatusContrato.ATIVO
        contrato.assinado_em = timezone.now()
        contrato.save(update_fields=['status', 'assinado_em', 'atualizado_em'])
        self.imovel.status = Imovel.StatusImovel.LOCADO
        self.imovel.save(update_fields=['status', 'atualizado_em'])
        return contrato

    def test_proprietario_inicia_rascunho_de_contrato_pelo_chat(self):
        self.client.force_login(self.proprietario)

        response = self.client.get(reverse('contratos:iniciar_por_conversa', args=[self.conversa.id]))

        self.imovel.refresh_from_db()
        contrato = ContratoLocacao.objects.get()
        self.assertRedirects(response, reverse('contratos:editar', args=[contrato.id]))
        self.assertEqual(contrato.imovel, self.imovel)
        self.assertEqual(contrato.proprietario, self.proprietario)
        self.assertEqual(contrato.locatario, self.locatario)
        self.assertEqual(contrato.titulo_imovel_snapshot, self.imovel.titulo)
        self.assertEqual(contrato.valor_aluguel, self.imovel.aluguel_mensal)

    def test_locatario_nao_inicia_contrato(self):
        self.client.force_login(self.locatario)

        response = self.client.get(reverse('contratos:iniciar_por_conversa', args=[self.conversa.id]))

        self.assertEqual(response.status_code, 403)
        self.assertFalse(ContratoLocacao.objects.exists())

    def test_botao_de_criar_contrato_aparece_apenas_para_proprietario(self):
        self.client.force_login(self.proprietario)
        response = self.client.get(reverse('chat:conversa', args=[self.conversa.id]))
        self.assertContains(response, 'Criar contrato')

        self.client.force_login(self.locatario)
        response = self.client.get(reverse('chat:conversa', args=[self.conversa.id]))
        self.assertNotContains(response, 'Criar contrato')

    def test_proprietario_abre_tela_de_edicao_do_contrato(self):
        contrato = self._criar_rascunho()

        response = self.client.get(reverse('contratos:editar', args=[contrato.id]))

        self.assertContains(response, contrato.numero_contrato)
        self.assertContains(response, 'Salvar alterações')
        self.assertContains(response, 'https://www.google.com/maps?q=')
        self.assertContains(response, 'output=embed')

    def test_publicar_contrato_notifica_locatario_no_chat(self):
        contrato = self._criar_rascunho()
        dados = self._dados_form(contrato)
        dados['acao'] = 'publicar'

        response = self.client.post(reverse('contratos:editar', args=[contrato.id]), dados)

        contrato.refresh_from_db()
        mensagem = Mensagem.objects.get()
        self.assertRedirects(response, reverse('contratos:editar', args=[contrato.id]))
        self.assertEqual(contrato.status, ContratoLocacao.StatusContrato.PENDENTE_ASSINATURA)
        self.assertEqual(mensagem.conversa, self.conversa)
        self.assertEqual(mensagem.remetente, self.proprietario)
        self.assertIn('Contrato publicado para revisao', mensagem.texto)

        self.client.force_login(self.locatario)
        response = self.client.get(reverse('chat:conversa', args=[self.conversa.id]))
        self.assertContains(response, 'Revisar e aprovar')

    def test_locatario_solicita_alteracoes_e_contrato_fica_em_alteracoes_solicitadas(self):
        contrato = self._criar_rascunho()
        dados = self._dados_form(contrato)
        dados['acao'] = 'publicar'
        self.client.post(reverse('contratos:editar', args=[contrato.id]), dados)

        self.client.force_login(self.locatario)
        response = self.client.post(
            reverse('contratos:solicitar_alteracoes', args=[contrato.id]),
            {'texto': 'Ajustar o dia de vencimento para 10.'},
        )

        contrato.refresh_from_db()
        self.assertRedirects(response, reverse('chat:conversa', args=[self.conversa.id]))
        self.assertEqual(contrato.status, ContratoLocacao.StatusContrato.ALTERACOES_SOLICITADAS)
        self.assertTrue(Mensagem.objects.filter(remetente=self.locatario, texto__contains='Ajustar o dia de vencimento').exists())

    def test_proprietario_envia_versao_atualizada_apos_pedido_de_alteracoes(self):
        contrato = self._criar_rascunho()
        dados = self._dados_form(contrato)
        dados['acao'] = 'publicar'
        self.client.post(reverse('contratos:editar', args=[contrato.id]), dados)

        self.client.force_login(self.locatario)
        self.client.post(
            reverse('contratos:solicitar_alteracoes', args=[contrato.id]),
            {'texto': 'Ajustar o dia de vencimento para 10.'},
        )

        contrato.refresh_from_db()
        self.client.force_login(self.proprietario)
        response = self.client.get(reverse('contratos:editar', args=[contrato.id]))
        self.assertContains(response, 'Enviar versao atualizada')

        dados = self._dados_form(contrato)
        dados['dia_vencimento'] = '10'
        dados['acao'] = 'publicar'
        self.client.post(reverse('contratos:editar', args=[contrato.id]), dados)

        contrato.refresh_from_db()
        self.assertEqual(contrato.status, ContratoLocacao.StatusContrato.PENDENTE_ASSINATURA)
        self.assertEqual(contrato.dia_vencimento, 10)
        self.assertTrue(Mensagem.objects.filter(remetente=self.proprietario, texto__contains='Contrato atualizado para revisao').exists())

    def test_locatario_aprova_contrato(self):
        contrato = self._criar_rascunho()
        dados = self._dados_form(contrato)
        dados['acao'] = 'publicar'
        self.client.post(reverse('contratos:editar', args=[contrato.id]), dados)

        self.client.force_login(self.locatario)
        response = self.client.post(reverse('contratos:aprovar', args=[contrato.id]))

        contrato.refresh_from_db()
        self.assertRedirects(response, reverse('contratos:revisar', args=[contrato.id]))
        self.assertEqual(contrato.status, ContratoLocacao.StatusContrato.APROVADO_LOCATARIO)
        self.assertIsNone(contrato.assinado_em)

    def test_proprietario_nao_edita_contrato_pendente_ou_aprovado(self):
        contrato = self._criar_rascunho()
        dados = self._dados_form(contrato)
        dados['acao'] = 'publicar'
        self.client.post(reverse('contratos:editar', args=[contrato.id]), dados)

        contrato.refresh_from_db()
        dados = self._dados_form(contrato)
        dados['valor_aluguel'] = '9999.00'
        response = self.client.post(reverse('contratos:editar', args=[contrato.id]), dados)

        contrato.refresh_from_db()
        self.assertRedirects(response, reverse('contratos:editar', args=[contrato.id]))
        self.assertEqual(contrato.status, ContratoLocacao.StatusContrato.PENDENTE_ASSINATURA)
        self.assertEqual(str(contrato.valor_aluguel), '2500.00')

        self.client.force_login(self.locatario)
        self.client.post(reverse('contratos:aprovar', args=[contrato.id]))

        self.client.force_login(self.proprietario)
        contrato.refresh_from_db()
        dados = self._dados_form(contrato)
        dados['valor_aluguel'] = '9999.00'
        self.client.post(reverse('contratos:editar', args=[contrato.id]), dados)

        contrato.refresh_from_db()
        self.assertEqual(contrato.status, ContratoLocacao.StatusContrato.APROVADO_LOCATARIO)
        self.assertEqual(str(contrato.valor_aluguel), '2500.00')

    def test_aprovacao_final_do_proprietario_loca_imovel_e_fecha_outros_chats(self):
        outro_locatario = self.UserModel.objects.create_user(
            email='outro-locatario@example.com',
            password='SenhaForte123!',
            nome_completo='Carla Interessada',
            cpf='333.333.333-33',
            data_nascimento='1994-03-15',
            telefone='(91) 99999-3333',
            endereco_atual='Rua de Carla, 300',
        )
        outra_conversa = Conversa.objects.create(
            imovel=self.imovel,
            proprietario=self.proprietario,
            locatario=outro_locatario,
        )
        contrato = self._criar_rascunho()
        dados = self._dados_form(contrato)
        dados['acao'] = 'publicar'
        self.client.post(reverse('contratos:editar', args=[contrato.id]), dados)

        self.client.force_login(self.locatario)
        self.client.post(reverse('contratos:aprovar', args=[contrato.id]))

        self.client.force_login(self.proprietario)
        response = self.client.post(reverse('contratos:aprovar_proprietario', args=[contrato.id]))

        contrato.refresh_from_db()
        self.imovel.refresh_from_db()
        self.conversa.refresh_from_db()
        outra_conversa.refresh_from_db()
        self.assertRedirects(response, reverse('contratos:editar', args=[contrato.id]))
        self.assertEqual(contrato.status, ContratoLocacao.StatusContrato.ATIVO)
        self.assertIsNotNone(contrato.assinado_em)
        self.assertEqual(self.imovel.status, Imovel.StatusImovel.LOCADO)
        self.assertEqual(self.conversa.status, Conversa.StatusConversa.ATIVA)
        self.assertEqual(outra_conversa.status, Conversa.StatusConversa.ENCERRADA)
        self.assertTrue(Mensagem.objects.filter(conversa=outra_conversa, texto__contains='imovel foi locado').exists())

        response = self.client.get(reverse('imovelpublico', args=[self.imovel.id]))
        self.assertEqual(response.status_code, 404)

    def test_botao_de_solicitar_termino_aparece_para_locador_e_locatario(self):
        contrato = self._criar_contrato_ativo()

        response = self.client.get(reverse('contratos:editar', args=[contrato.id]))
        self.assertContains(response, 'Solicitar término')
        self.assertContains(response, reverse('contratos:solicitar_termino', args=[contrato.id]))

        self.client.force_login(self.locatario)
        response = self.client.get(reverse('contratos:revisar', args=[contrato.id]))
        self.assertContains(response, 'Solicitar término')
        self.assertContains(response, reverse('contratos:solicitar_termino', args=[contrato.id]))

    def test_locador_solicita_termino_e_locatario_aprova(self):
        contrato = self._criar_contrato_ativo()

        response = self.client.post(reverse('contratos:solicitar_termino', args=[contrato.id]))
        contrato.refresh_from_db()
        self.assertRedirects(response, reverse('contratos:editar', args=[contrato.id]))
        self.assertEqual(contrato.status, ContratoLocacao.StatusContrato.ATIVO)
        self.assertEqual(contrato.termino_solicitado_por, self.proprietario)
        self.assertIsNotNone(contrato.termino_solicitado_em)

        self.client.force_login(self.locatario)
        response = self.client.get(reverse('contratos:revisar', args=[contrato.id]))
        self.assertContains(response, 'Aprovar término')

        response = self.client.post(reverse('contratos:aprovar_termino', args=[contrato.id]))
        contrato.refresh_from_db()
        self.imovel.refresh_from_db()
        self.assertRedirects(response, reverse('contratos:revisar', args=[contrato.id]))
        self.assertEqual(contrato.status, ContratoLocacao.StatusContrato.ENCERRADO)
        self.assertEqual(contrato.termino_aprovado_por, self.locatario)
        self.assertIsNotNone(contrato.termino_aprovado_em)
        self.assertIsNotNone(contrato.encerrado_em)
        self.assertEqual(self.imovel.status, Imovel.StatusImovel.DISPONIVEL)
        self.assertTrue(Mensagem.objects.filter(texto__contains='contrato foi encerrado').exists())

    def test_locatario_solicita_termino_e_locador_aprova(self):
        contrato = self._criar_contrato_ativo()
        self.client.force_login(self.locatario)

        response = self.client.post(reverse('contratos:solicitar_termino', args=[contrato.id]))
        contrato.refresh_from_db()
        self.assertRedirects(response, reverse('contratos:revisar', args=[contrato.id]))
        self.assertEqual(contrato.termino_solicitado_por, self.locatario)

        self.client.force_login(self.proprietario)
        response = self.client.post(reverse('contratos:aprovar_termino', args=[contrato.id]))
        contrato.refresh_from_db()
        self.assertRedirects(response, reverse('contratos:editar', args=[contrato.id]))
        self.assertEqual(contrato.status, ContratoLocacao.StatusContrato.ENCERRADO)
        self.assertEqual(contrato.termino_aprovado_por, self.proprietario)

    def test_solicitante_nao_pode_aprovar_o_proprio_pedido_de_termino(self):
        contrato = self._criar_contrato_ativo()
        self.client.post(reverse('contratos:solicitar_termino', args=[contrato.id]))

        response = self.client.post(reverse('contratos:aprovar_termino', args=[contrato.id]))

        contrato.refresh_from_db()
        self.imovel.refresh_from_db()
        self.assertRedirects(response, reverse('contratos:editar', args=[contrato.id]))
        self.assertEqual(contrato.status, ContratoLocacao.StatusContrato.ATIVO)
        self.assertIsNone(contrato.termino_aprovado_por)
        self.assertEqual(self.imovel.status, Imovel.StatusImovel.LOCADO)
