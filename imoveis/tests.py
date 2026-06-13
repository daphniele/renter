from unittest import mock

from cloudinary import CloudinaryResource
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from chat.models import Conversa, Mensagem

from .models import Imovel, ImovelFoto, InteresseImovel


def _cloudinary_resource(public_id, version='1'):
    return CloudinaryResource(
        public_id=public_id,
        format='jpg',
        version=version,
        type='upload',
        resource_type='image',
    )


def _cloudinary_raw_resource(public_id, version='1'):
    return CloudinaryResource(
        public_id=public_id,
        format='pdf',
        version=version,
        type='upload',
        resource_type='raw',
    )


class CadastroImovelTests(TestCase):
    def setUp(self):
        self.UserModel = get_user_model()
        self.proprietario = self.UserModel.objects.create_user(
            email='proprietario@example.com',
            password='SenhaForte123!',
            nome_completo='Paula Proprietaria',
            tipo_conta=self.UserModel.TipoConta.PROPRIETARIO,
        )
        self.outro_proprietario = self.UserModel.objects.create_user(
            email='outro@example.com',
            password='SenhaForte123!',
            nome_completo='Otavio Outro',
            tipo_conta=self.UserModel.TipoConta.PROPRIETARIO,
        )

    def test_proprietario_cadastra_imovel_com_sucesso(self):
        self.client.force_login(self.proprietario)

        response = self.client.post(
            reverse('cadastroimoveis'),
            {
                'titulo': 'Apartamento com varanda gourmet',
                'descricao': 'Apartamento amplo, reformado e perto do centro.',
                'tipo_imovel': Imovel.TipoImovel.APARTAMENTO,
                'aluguel_mensal': '2500.00',
                'condominio': '450.00',
                'iptu': '120.00',
                'area_m2': '95',
                'quartos': '3',
                'suites': '1',
                'banheiros': '2',
                'vagas': '2',
                'wifi': 'on',
                'pet_friendly': 'on',
                'varanda': 'on',
                'endereco_completo': 'Rua das Flores, 123, Apto 302',
                'bairro': Imovel.Bairro.CENTRO,
            },
        )

        self.assertRedirects(response, reverse('cadastroimoveis'))
        imovel = Imovel.objects.get()
        self.assertEqual(imovel.proprietario, self.proprietario)
        self.assertEqual(imovel.titulo, 'Apartamento com varanda gourmet')
        self.assertTrue(imovel.wifi)
        self.assertTrue(imovel.pet_friendly)
        self.assertTrue(imovel.varanda)

    @mock.patch('imoveis.views.cloudinary_configurado', return_value=True)
    @mock.patch('cloudinary.models.uploader.upload_resource')
    def test_proprietario_cadastra_imovel_com_foto(self, upload_resource_mock, _cloudinary_configurado_mock):
        upload_resource_mock.return_value = _cloudinary_resource('renter/imoveis/capa-principal')
        self.client.force_login(self.proprietario)

        response = self.client.post(
            reverse('cadastroimoveis'),
            {
                'titulo': 'Apartamento com foto',
                'descricao': 'Agora com galeria real.',
                'tipo_imovel': Imovel.TipoImovel.APARTAMENTO,
                'aluguel_mensal': '2600.00',
                'area_m2': '88',
                'quartos': '2',
                'banheiros': '2',
                'endereco_completo': 'Rua da Imagem, 50',
                'bairro': Imovel.Bairro.CENTRO,
                'foto_uploads': SimpleUploadedFile('capa.jpg', b'fake-image', content_type='image/jpeg'),
            },
        )

        self.assertRedirects(response, reverse('cadastroimoveis'))
        self.assertEqual(ImovelFoto.objects.count(), 1)
        foto = ImovelFoto.objects.get()
        self.assertEqual(foto.imagem.public_id, 'renter/imoveis/capa-principal')

    @mock.patch('imoveis.views.cloudinary_configurado', return_value=True)
    @mock.patch('cloudinary.models.uploader.upload_resource')
    def test_proprietario_cadastra_imovel_com_documento_pdf(self, upload_resource_mock, _cloudinary_configurado_mock):
        upload_resource_mock.return_value = _cloudinary_raw_resource('renter/documentos/matricula-123')
        self.client.force_login(self.proprietario)

        response = self.client.post(
            reverse('cadastroimoveis'),
            {
                'titulo': 'Apartamento com documento',
                'descricao': 'Com documento PDF enviado.',
                'tipo_imovel': Imovel.TipoImovel.APARTAMENTO,
                'aluguel_mensal': '2800.00',
                'area_m2': '90',
                'quartos': '3',
                'banheiros': '2',
                'endereco_completo': 'Rua Documento, 99',
                'bairro': Imovel.Bairro.CENTRO,
                'documento_propriedade_upload': SimpleUploadedFile('matricula.pdf', b'%PDF-1.4 fake', content_type='application/pdf'),
            },
        )

        self.assertRedirects(response, reverse('cadastroimoveis'))
        imovel = Imovel.objects.get(titulo='Apartamento com documento')
        self.assertEqual(imovel.documento_propriedade.public_id, 'renter/documentos/matricula-123')

    @mock.patch('imoveis.views.cloudinary_configurado', return_value=False)
    @mock.patch('cloudinary.models.uploader.upload_resource')
    def test_upload_de_foto_sem_cloudinary_configurado_exibe_erro(self, upload_resource_mock, _cloudinary_configurado_mock):
        self.client.force_login(self.proprietario)

        response = self.client.post(
            reverse('cadastroimoveis'),
            {
                'titulo': 'Apartamento com foto sem config',
                'descricao': 'Tentativa de envio sem credenciais.',
                'tipo_imovel': Imovel.TipoImovel.APARTAMENTO,
                'aluguel_mensal': '2600.00',
                'area_m2': '88',
                'quartos': '2',
                'banheiros': '2',
                'endereco_completo': 'Rua da Imagem, 50',
                'bairro': Imovel.Bairro.CENTRO,
                'foto_uploads': SimpleUploadedFile('capa.jpg', b'fake-image', content_type='image/jpeg'),
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Configure CLOUDINARY_CLOUD_NAME')
        self.assertEqual(ImovelFoto.objects.count(), 0)
        upload_resource_mock.assert_not_called()

    @mock.patch('imoveis.views.cloudinary_configurado', return_value=False)
    @mock.patch('cloudinary.models.uploader.upload_resource')
    def test_upload_de_documento_sem_cloudinary_configurado_exibe_erro(self, upload_resource_mock, _cloudinary_configurado_mock):
        self.client.force_login(self.proprietario)

        response = self.client.post(
            reverse('cadastroimoveis'),
            {
                'titulo': 'Apartamento com doc sem config',
                'descricao': 'Tentativa de envio sem credenciais.',
                'tipo_imovel': Imovel.TipoImovel.APARTAMENTO,
                'aluguel_mensal': '2600.00',
                'area_m2': '88',
                'quartos': '2',
                'banheiros': '2',
                'endereco_completo': 'Rua da Imagem, 50',
                'bairro': Imovel.Bairro.CENTRO,
                'documento_propriedade_upload': SimpleUploadedFile('matricula.pdf', b'%PDF-1.4 fake', content_type='application/pdf'),
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Configure CLOUDINARY_CLOUD_NAME')
        upload_resource_mock.assert_not_called()

    def test_documento_invalido_precisa_ser_pdf(self):
        self.client.force_login(self.proprietario)

        response = self.client.post(
            reverse('cadastroimoveis'),
            {
                'titulo': 'Apartamento com documento errado',
                'descricao': 'Tentativa de envio de arquivo errado.',
                'tipo_imovel': Imovel.TipoImovel.APARTAMENTO,
                'aluguel_mensal': '2600.00',
                'area_m2': '88',
                'quartos': '2',
                'banheiros': '2',
                'endereco_completo': 'Rua da Imagem, 50',
                'bairro': Imovel.Bairro.CENTRO,
                'documento_propriedade_upload': SimpleUploadedFile('matricula.txt', b'nao-pdf', content_type='text/plain'),
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'deve ser um arquivo PDF')

    def test_formulario_invalido_retorna_erros(self):
        self.client.force_login(self.proprietario)

        response = self.client.post(
            reverse('cadastroimoveis'),
            {
                'titulo': '',
                'descricao': '',
                'tipo_imovel': '',
                'aluguel_mensal': '',
                'area_m2': '',
                'quartos': '',
                'banheiros': '',
                'endereco_completo': '',
                'bairro': '',
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(Imovel.objects.count(), 0)
        self.assertIn('titulo', response.context['form'].errors)
        self.assertIn('descricao', response.context['form'].errors)
        self.assertIn('aluguel_mensal', response.context['form'].errors)

    def test_cadastro_exibe_mapa_do_google_para_localizacao(self):
        self.client.force_login(self.proprietario)

        response = self.client.get(reverse('cadastroimoveis'))

        self.assertContains(response, 'id="mapa-localizacao-imovel"')
        self.assertContains(response, 'https://www.google.com/maps?q=')
        self.assertContains(response, 'output=embed')
        self.assertContains(response, 'Chapecó')
        self.assertContains(response, 'atualizarMapa')

    def test_proprietario_visualiza_detalhes_do_proprio_imovel(self):
        imovel = Imovel.objects.create(
            proprietario=self.proprietario,
            titulo='Cobertura com area gourmet',
            descricao='Cobertura completa com vista aberta para a cidade.',
            tipo_imovel=Imovel.TipoImovel.APARTAMENTO,
            aluguel_mensal='3900.00',
            condominio='700.00',
            iptu='180.00',
            area_m2=150,
            quartos=3,
            suites=2,
            banheiros=3,
            vagas=2,
            wifi=True,
            churrasqueira=True,
            varanda=True,
            endereco_completo='Rua Central, 200',
            bairro=Imovel.Bairro.CENTRO,
        )

        self.client.force_login(self.proprietario)
        response = self.client.get(reverse('detalheimovel', args=[imovel.id]))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['imovel'], imovel)
        self.assertContains(response, 'Cobertura com area gourmet')
        self.assertContains(response, 'Rua Central, 200')
        self.assertContains(response, 'Disponível')

    def test_proprietario_pode_editar_o_proprio_imovel(self):
        imovel = Imovel.objects.create(
            proprietario=self.proprietario,
            titulo='Apartamento antigo',
            descricao='Descricao inicial.',
            tipo_imovel=Imovel.TipoImovel.APARTAMENTO,
            aluguel_mensal='2200.00',
            area_m2=80,
            quartos=2,
            banheiros=1,
            endereco_completo='Rua Um, 10',
            bairro=Imovel.Bairro.EFAPI,
        )

        self.client.force_login(self.proprietario)
        response = self.client.post(
            reverse('editarimovel', args=[imovel.id]),
            {
                'titulo': 'Apartamento reformado',
                'descricao': 'Descricao atualizada com mais detalhes.',
                'tipo_imovel': Imovel.TipoImovel.APARTAMENTO,
                'aluguel_mensal': '2450.00',
                'condominio': '320.00',
                'iptu': '90.00',
                'area_m2': '82',
                'quartos': '2',
                'suites': '1',
                'banheiros': '2',
                'vagas': '1',
                'wifi': 'on',
                'academia': 'on',
                'endereco_completo': 'Rua Um, 10, Apto 12',
                'bairro': Imovel.Bairro.CENTRO,
            },
        )

        self.assertRedirects(response, reverse('detalheimovel', args=[imovel.id]))
        imovel.refresh_from_db()
        self.assertEqual(imovel.titulo, 'Apartamento reformado')
        self.assertEqual(str(imovel.aluguel_mensal), '2450.00')
        self.assertEqual(imovel.bairro, Imovel.Bairro.CENTRO)
        self.assertTrue(imovel.wifi)
        self.assertTrue(imovel.academia)

    @mock.patch('imoveis.views.cloudinary_configurado', return_value=True)
    @mock.patch('cloudinary.models.uploader.upload_resource')
    def test_proprietario_pode_adicionar_e_remover_fotos_na_edicao(self, upload_resource_mock, _cloudinary_configurado_mock):
        upload_resource_mock.return_value = _cloudinary_resource('renter/imoveis/foto-nova')
        imovel = Imovel.objects.create(
            proprietario=self.proprietario,
            titulo='Apartamento com fotos',
            descricao='Descricao inicial.',
            tipo_imovel=Imovel.TipoImovel.APARTAMENTO,
            aluguel_mensal='2200.00',
            area_m2=80,
            quartos=2,
            banheiros=1,
            endereco_completo='Rua Um, 10',
            bairro=Imovel.Bairro.EFAPI,
        )
        foto_antiga = ImovelFoto.objects.create(
            imovel=imovel,
            imagem=_cloudinary_resource('renter/imoveis/foto-antiga'),
            ordem=0,
        )

        self.client.force_login(self.proprietario)
        response = self.client.post(
            reverse('editarimovel', args=[imovel.id]),
            {
                'titulo': 'Apartamento com fotos',
                'descricao': 'Descricao inicial.',
                'tipo_imovel': Imovel.TipoImovel.APARTAMENTO,
                'aluguel_mensal': '2200.00',
                'area_m2': '80',
                'quartos': '2',
                'banheiros': '1',
                'endereco_completo': 'Rua Um, 10',
                'bairro': Imovel.Bairro.EFAPI,
                'fotos_para_remover': str(foto_antiga.id),
                'foto_uploads': SimpleUploadedFile('nova.jpg', b'new-image', content_type='image/jpeg'),
            },
        )

        self.assertRedirects(response, reverse('detalheimovel', args=[imovel.id]))
        self.assertEqual(ImovelFoto.objects.count(), 1)
        self.assertEqual(ImovelFoto.objects.get().imagem.public_id, 'renter/imoveis/foto-nova')

    def test_proprietario_nao_acessa_imovel_de_outro_proprietario(self):
        imovel = Imovel.objects.create(
            proprietario=self.outro_proprietario,
            titulo='Casa sigilosa',
            descricao='Nao deve aparecer para outro proprietario.',
            tipo_imovel=Imovel.TipoImovel.CASA,
            aluguel_mensal='3000.00',
            area_m2=120,
            quartos=3,
            banheiros=2,
            endereco_completo='Rua Oculta, 45',
            bairro=Imovel.Bairro.BELA_VISTA,
        )

        self.client.force_login(self.proprietario)

        detalhe = self.client.get(reverse('detalheimovel', args=[imovel.id]))
        edicao = self.client.get(reverse('editarimovel', args=[imovel.id]))

        self.assertEqual(detalhe.status_code, 404)
        self.assertEqual(edicao.status_code, 404)


class ImovelPublicoTests(TestCase):
    def setUp(self):
        self.UserModel = get_user_model()
        self.proprietario = self.UserModel.objects.create_user(
            email='dono@example.com',
            password='SenhaForte123!',
            nome_completo='Dora Dona',
            tipo_conta=self.UserModel.TipoConta.PROPRIETARIO,
        )
        self.locatario = self.UserModel.objects.create_user(
            email='locatario@example.com',
            password='SenhaForte123!',
            nome_completo='Lucas Locatario',
            tipo_conta=self.UserModel.TipoConta.LOCATARIO,
        )
        self.imovel = Imovel.objects.create(
            proprietario=self.proprietario,
            titulo='Loft mobiliado no centro',
            descricao='Loft completo e pronto para morar.',
            tipo_imovel=Imovel.TipoImovel.LOFT,
            aluguel_mensal='2100.00',
            condominio='250.00',
            area_m2=48,
            quartos=1,
            banheiros=1,
            wifi=True,
            mobiliado=True,
            endereco_completo='Rua Principal, 500',
            bairro=Imovel.Bairro.CENTRO,
            documento_propriedade=_cloudinary_raw_resource('renter/documentos/loft-centro'),
        )

    def test_visitante_pode_acessar_pagina_publica_do_imovel(self):
        response = self.client.get(reverse('imovelpublico', args=[self.imovel.id]))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Loft mobiliado no centro')
        self.assertContains(response, 'Entrar para demonstrar interesse')
        self.assertNotContains(response, 'renter/documentos/loft-centro')

    def test_locatario_pode_registrar_interesse_em_imovel(self):
        self.client.force_login(self.locatario)

        response = self.client.post(
            reverse('registrarinteresse', args=[self.imovel.id]),
            {'mensagem_interesse': 'Tenho interesse em visitar ainda esta semana.'},
            follow=True,
        )

        self.assertEqual(InteresseImovel.objects.count(), 1)
        interesse = InteresseImovel.objects.get()
        conversa = Conversa.objects.get()
        mensagem = Mensagem.objects.get()

        self.assertRedirects(response, reverse('chat:conversa', args=[conversa.id]))
        self.assertEqual(interesse.imovel, self.imovel)
        self.assertEqual(interesse.locatario, self.locatario)
        self.assertEqual(interesse.mensagem, 'Tenho interesse em visitar ainda esta semana.')
        self.assertEqual(conversa.imovel, self.imovel)
        self.assertEqual(conversa.proprietario, self.proprietario)
        self.assertEqual(conversa.locatario, self.locatario)
        self.assertEqual(mensagem.conversa, conversa)
        self.assertEqual(mensagem.remetente, self.locatario)
        self.assertEqual(mensagem.texto, 'Tenho interesse em visitar ainda esta semana.')
        self.assertContains(response, 'Seu interesse foi registrado')

    def test_locatario_pode_atualizar_interesse_existente(self):
        InteresseImovel.objects.create(
            imovel=self.imovel,
            locatario=self.locatario,
            mensagem='Mensagem inicial.',
        )
        self.client.force_login(self.locatario)

        response = self.client.post(
            reverse('registrarinteresse', args=[self.imovel.id]),
            {'mensagem_interesse': 'Consigo visitar no sabado pela manha.'},
            follow=True,
        )

        self.assertEqual(InteresseImovel.objects.count(), 1)
        interesse = InteresseImovel.objects.get()
        conversa = Conversa.objects.get()

        self.assertRedirects(response, reverse('chat:conversa', args=[conversa.id]))
        self.assertEqual(interesse.mensagem, 'Consigo visitar no sabado pela manha.')
        self.assertEqual(Mensagem.objects.count(), 1)
        self.assertEqual(Mensagem.objects.get().texto, 'Consigo visitar no sabado pela manha.')
        self.assertContains(response, 'Abrimos uma conversa com o proprietario')

    def test_proprietario_nao_pode_registrar_interesse_no_proprio_imovel(self):
        self.client.force_login(self.proprietario)

        response = self.client.post(reverse('registrarinteresse', args=[self.imovel.id]), follow=True)

        self.assertRedirects(response, reverse('imovelpublico', args=[self.imovel.id]))
        self.assertEqual(InteresseImovel.objects.count(), 0)
        self.assertContains(response, 'Somente contas de locatario podem registrar interesse')
