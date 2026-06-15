from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from contratos.models import ContratoLocacao
from imoveis.models import Imovel


class AutenticacaoFlowTests(TestCase):
    def setUp(self):
        self.UserModel = get_user_model()

    def test_cadastro_valido_cria_usuario_e_inicia_sessao(self):
        response = self.client.post(
            reverse('usuarios:cadastro'),
            {
                'nome_completo': 'Ana Proprietaria',
                'email': 'ana@example.com',
                'tipo_conta': self.UserModel.TipoConta.PROPRIETARIO,
                'password1': 'SenhaForte123!',
                'password2': 'SenhaForte123!',
                'aceite_termos': 'on',
            },
        )

        self.assertRedirects(response, reverse('usuarios:minha_conta'))
        usuario = self.UserModel.objects.get(email='ana@example.com')
        self.assertNotEqual(usuario.password, 'SenhaForte123!')
        self.assertTrue(usuario.check_password('SenhaForte123!'))
        self.assertEqual(int(self.client.session['_auth_user_id']), usuario.pk)

    def test_cadastro_com_email_repetido_falha(self):
        self.UserModel.objects.create_user(
            email='ana@example.com',
            password='SenhaForte123!',
            nome_completo='Ana Existente',
        )

        response = self.client.post(
            reverse('usuarios:cadastro'),
            {
                'nome_completo': 'Ana Duplicada',
                'email': 'ana@example.com',
                'tipo_conta': self.UserModel.TipoConta.LOCATARIO,
                'password1': 'SenhaForte123!',
                'password2': 'SenhaForte123!',
                'aceite_termos': 'on',
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Já existe uma conta cadastrada com este e-mail.')

    def test_cadastro_com_senhas_diferentes_falha(self):
        response = self.client.post(
            reverse('usuarios:cadastro'),
            {
                'nome_completo': 'Ana Teste',
                'email': 'ana@example.com',
                'tipo_conta': self.UserModel.TipoConta.LOCATARIO,
                'password1': 'SenhaForte123!',
                'password2': 'SenhaDiferente123!',
                'aceite_termos': 'on',
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'As senhas informadas não coincidem.')

    def test_login_valido_respeita_next(self):
        self.UserModel.objects.create_user(
            email='ana@example.com',
            password='SenhaForte123!',
            nome_completo='Ana Login',
        )

        response = self.client.post(
            reverse('usuarios:entrar'),
            {
                'email': 'ana@example.com',
                'password': 'SenhaForte123!',
                'next': reverse('informacoescadastro'),
            },
        )

        self.assertRedirects(response, reverse('informacoescadastro'))

    def test_login_invalido_exibe_erro(self):
        self.UserModel.objects.create_user(
            email='ana@example.com',
            password='SenhaForte123!',
            nome_completo='Ana Login',
        )

        response = self.client.post(
            reverse('usuarios:entrar'),
            {
                'email': 'ana@example.com',
                'password': 'senha-errada',
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'E-mail ou senha inválidos.')

    def test_logout_encerra_sessao(self):
        usuario = self.UserModel.objects.create_user(
            email='ana@example.com',
            password='SenhaForte123!',
            nome_completo='Ana Login',
        )
        self.client.force_login(usuario)

        response = self.client.get(reverse('usuarios:sair'))

        self.assertRedirects(response, reverse('index'))
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_usuario_anonimo_pode_acessar_informacoes_de_cadastro(self):
        response = self.client.get(reverse('informacoescadastro'))

        self.assertEqual(response.status_code, 200)

    def test_usuario_anonimo_e_redirecionado_para_login_ao_abrir_cadastro_de_imovel(self):
        response = self.client.get(reverse('cadastroimoveis'))

        self.assertRedirects(
            response,
            f"{reverse('usuarios:entrar')}?next={reverse('cadastroimoveis')}",
        )

    def test_locatario_nao_acessa_cadastro_de_imovel(self):
        usuario = self.UserModel.objects.create_user(
            email='locatario@example.com',
            password='SenhaForte123!',
            nome_completo='Leo Locatario',
            tipo_conta=self.UserModel.TipoConta.LOCATARIO,
        )
        self.client.force_login(usuario)

        response = self.client.get(reverse('cadastroimoveis'))

        self.assertRedirects(response, reverse('usuarios:minha_conta'))
        messages = list(response.wsgi_request._messages)
        self.assertTrue(any('exclusiva para contas de proprietario' in str(message) for message in messages))

    def test_proprietario_acessa_paginas_protegidas(self):
        usuario = self.UserModel.objects.create_user(
            email='prop@example.com',
            password='SenhaForte123!',
            nome_completo='Paula Proprietaria',
            tipo_conta=self.UserModel.TipoConta.PROPRIETARIO,
        )
        self.client.force_login(usuario)

        informacoes = self.client.get(reverse('informacoescadastro'))
        cadastro = self.client.get(reverse('cadastroimoveis'))

        self.assertEqual(informacoes.status_code, 200)
        self.assertEqual(cadastro.status_code, 200)

    def test_header_muda_quando_usuario_esta_autenticado(self):
        anonimo = self.client.get(reverse('index'))
        self.assertContains(anonimo, reverse('usuarios:entrar'))
        self.assertContains(anonimo, reverse('usuarios:cadastro'))

        usuario = self.UserModel.objects.create_user(
            email='header@example.com',
            password='SenhaForte123!',
            nome_completo='Helena Header',
            tipo_conta=self.UserModel.TipoConta.PROPRIETARIO,
        )
        self.client.force_login(usuario)

        autenticado = self.client.get(reverse('index'))
        self.assertContains(autenticado, reverse('usuarios:minha_conta'))
        self.assertContains(autenticado, reverse('usuarios:sair'))
        self.assertContains(autenticado, 'Helena Header')

    def test_dashboard_do_proprietario_lista_apenas_os_proprios_imoveis(self):
        proprietario = self.UserModel.objects.create_user(
            email='painel@example.com',
            password='SenhaForte123!',
            nome_completo='Priscila Painel',
            tipo_conta=self.UserModel.TipoConta.PROPRIETARIO,
        )
        outro_proprietario = self.UserModel.objects.create_user(
            email='outro@example.com',
            password='SenhaForte123!',
            nome_completo='Otavio Outro',
            tipo_conta=self.UserModel.TipoConta.PROPRIETARIO,
        )
        Imovel.objects.create(
            proprietario=proprietario,
            titulo='Cobertura com terraco',
            descricao='Vista aberta e acabamentos novos.',
            tipo_imovel=Imovel.TipoImovel.APARTAMENTO,
            aluguel_mensal='4200.00',
            area_m2=140,
            quartos=3,
            banheiros=3,
            endereco_completo='Rua Alfa, 100',
            bairro=Imovel.Bairro.CENTRO,
        )
        Imovel.objects.create(
            proprietario=outro_proprietario,
            titulo='Casa de outro usuario',
            descricao='Nao deveria aparecer no painel errado.',
            tipo_imovel=Imovel.TipoImovel.CASA,
            aluguel_mensal='3100.00',
            area_m2=120,
            quartos=2,
            banheiros=2,
            endereco_completo='Rua Beta, 200',
            bairro=Imovel.Bairro.EFAPI,
        )

        self.client.force_login(proprietario)
        response = self.client.get(reverse('usuarios:minha_conta'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Meus anúncios')
        self.assertContains(response, 'Cobertura com terraco')
        self.assertNotContains(response, 'Casa de outro usuario')

    def test_dashboard_do_proprietario_sem_imoveis_exibe_estado_vazio(self):
        proprietario = self.UserModel.objects.create_user(
            email='vazio@example.com',
            password='SenhaForte123!',
            nome_completo='Valeria Vazia',
            tipo_conta=self.UserModel.TipoConta.PROPRIETARIO,
        )

        self.client.force_login(proprietario)
        response = self.client.get(reverse('usuarios:minha_conta'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Nenhum anúncio ainda')
        self.assertContains(response, reverse('cadastroimoveis'))

    def test_dashboard_mostra_card_para_completar_dados_cadastrais(self):
        usuario = self.UserModel.objects.create_user(
            email='dados-card@example.com',
            password='SenhaForte123!',
            nome_completo='Daniel Dados',
        )
        self.client.force_login(usuario)

        response = self.client.get(reverse('usuarios:minha_conta'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Cadastro incompleto')
        self.assertContains(response, 'Completar dados')
        self.assertContains(response, reverse('usuarios:dados_cadastrais'))
        self.assertNotContains(response, 'name="acao" value="atualizar_dados"')

    def test_tela_de_dados_cadastrais_atualiza_usuario(self):
        usuario = self.UserModel.objects.create_user(
            email='dados-form@example.com',
            password='SenhaForte123!',
            nome_completo='Fernanda Form',
        )
        self.client.force_login(usuario)

        response = self.client.get(reverse('usuarios:dados_cadastrais'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Complete suas informações')
        self.assertContains(response, 'Salvar dados')

        response = self.client.post(
            reverse('usuarios:dados_cadastrais'),
            {
                'nome_completo': 'Fernanda Completa',
                'email': 'fernanda-completa@example.com',
                'cpf': '123.456.789-09',
                'data_nascimento': '1992-04-20',
                'telefone': '(91) 99999-0000',
                'endereco_atual': 'Rua Nova, 123',
            },
        )

        usuario.refresh_from_db()
        self.assertRedirects(response, reverse('usuarios:minha_conta'))
        self.assertEqual(usuario.nome_completo, 'Fernanda Completa')
        self.assertEqual(usuario.email, 'fernanda-completa@example.com')
        self.assertEqual(usuario.cpf, '123.456.789-09')

    def test_dashboard_do_proprietario_lista_contratos_ativos_com_botao_de_termino(self):
        proprietario = self.UserModel.objects.create_user(
            email='locador-contrato@example.com',
            password='SenhaForte123!',
            nome_completo='Laura Locadora',
            tipo_conta=self.UserModel.TipoConta.PROPRIETARIO,
        )
        locatario = self.UserModel.objects.create_user(
            email='locatario-contrato@example.com',
            password='SenhaForte123!',
            nome_completo='Luis Locatario',
        )
        outro_proprietario = self.UserModel.objects.create_user(
            email='outro-locador-contrato@example.com',
            password='SenhaForte123!',
            nome_completo='Olivia Outro',
            tipo_conta=self.UserModel.TipoConta.PROPRIETARIO,
        )
        imovel = Imovel.objects.create(
            proprietario=proprietario,
            titulo='Apartamento com contrato ativo',
            descricao='Contrato deve aparecer no painel do locador.',
            tipo_imovel=Imovel.TipoImovel.APARTAMENTO,
            aluguel_mensal='2500.00',
            area_m2=70,
            quartos=2,
            banheiros=2,
            endereco_completo='Rua Contrato, 100',
            bairro=Imovel.Bairro.CENTRO,
            status=Imovel.StatusImovel.LOCADO,
        )
        outro_imovel = Imovel.objects.create(
            proprietario=outro_proprietario,
            titulo='Contrato de outro locador',
            descricao='Nao deve aparecer.',
            tipo_imovel=Imovel.TipoImovel.CASA,
            aluguel_mensal='1800.00',
            area_m2=80,
            quartos=2,
            banheiros=1,
            endereco_completo='Rua Outro Contrato, 200',
            bairro=Imovel.Bairro.EFAPI,
            status=Imovel.StatusImovel.LOCADO,
        )
        hoje = timezone.localdate()
        contrato = ContratoLocacao.objects.create(
            imovel=imovel,
            proprietario=proprietario,
            locatario=locatario,
            numero_contrato='RT-TEST-LOCADOR',
            status=ContratoLocacao.StatusContrato.ATIVO,
            proprietario_nome_snapshot=proprietario.nome_completo,
            proprietario_email_snapshot=proprietario.email,
            locatario_nome_snapshot=locatario.nome_completo,
            locatario_email_snapshot=locatario.email,
            endereco_imovel_snapshot=imovel.endereco_completo,
            titulo_imovel_snapshot=imovel.titulo,
            data_inicio=hoje,
            data_fim=hoje + timedelta(days=365),
            assinado_em=timezone.now(),
            valor_aluguel='2500.00',
            valor_condominio='300.00',
            valor_iptu='120.00',
            dia_vencimento=5,
            multa_atraso_percentual='2.00',
            juros_dia_percentual='0.033',
            tipo_garantia=ContratoLocacao.TipoGarantia.SEGURO_FIANCA,
            frequencia_reajuste_meses=12,
            indice_reajuste=ContratoLocacao.IndiceReajuste.IGPM,
        )
        ContratoLocacao.objects.create(
            imovel=outro_imovel,
            proprietario=outro_proprietario,
            locatario=locatario,
            numero_contrato='RT-TEST-OUTRO',
            status=ContratoLocacao.StatusContrato.ATIVO,
            proprietario_nome_snapshot=outro_proprietario.nome_completo,
            proprietario_email_snapshot=outro_proprietario.email,
            locatario_nome_snapshot=locatario.nome_completo,
            locatario_email_snapshot=locatario.email,
            endereco_imovel_snapshot=outro_imovel.endereco_completo,
            titulo_imovel_snapshot=outro_imovel.titulo,
            data_inicio=hoje,
            data_fim=hoje + timedelta(days=365),
            assinado_em=timezone.now(),
            valor_aluguel='1800.00',
            dia_vencimento=5,
            multa_atraso_percentual='2.00',
            juros_dia_percentual='0.033',
            tipo_garantia=ContratoLocacao.TipoGarantia.SEGURO_FIANCA,
            frequencia_reajuste_meses=12,
            indice_reajuste=ContratoLocacao.IndiceReajuste.IGPM,
        )

        self.client.force_login(proprietario)
        response = self.client.get(reverse('usuarios:minha_conta'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Contratos ativos')
        self.assertContains(response, 'Apartamento com contrato ativo')
        self.assertContains(response, 'Locatário: Luis Locatario')
        self.assertContains(response, reverse('contratos:editar', args=[contrato.id]))
        self.assertContains(response, reverse('contratos:solicitar_termino', args=[contrato.id]))
        self.assertContains(response, 'Solicitar término')
        self.assertNotContains(response, 'Contrato de outro locador')
