from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from imoveis.models import Imovel


class BuscaDeImoveisTests(TestCase):
    def setUp(self):
        self.UserModel = get_user_model()
        self.proprietario = self.UserModel.objects.create_user(
            email='busca@example.com',
            password='SenhaForte123!',
            nome_completo='Bianca Busca',
            tipo_conta=self.UserModel.TipoConta.PROPRIETARIO,
        )

        Imovel.objects.create(
            proprietario=self.proprietario,
            titulo='Apartamento central',
            descricao='Perto de tudo e pronto para morar.',
            tipo_imovel=Imovel.TipoImovel.APARTAMENTO,
            aluguel_mensal='2500.00',
            area_m2=75,
            quartos=2,
            banheiros=1,
            endereco_completo='Rua Alfa, 10',
            bairro=Imovel.Bairro.CENTRO,
        )
        Imovel.objects.create(
            proprietario=self.proprietario,
            titulo='Casa espacosa na Efapi',
            descricao='Casa ampla com patio grande.',
            tipo_imovel=Imovel.TipoImovel.CASA,
            aluguel_mensal='3200.00',
            area_m2=140,
            quartos=3,
            banheiros=2,
            endereco_completo='Rua Beta, 20',
            bairro=Imovel.Bairro.EFAPI,
        )

    def test_index_lista_imoveis_cadastrados(self):
        response = self.client.get(reverse('index'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Apartamento central')
        self.assertContains(response, 'Casa espacosa na Efapi')
        self.assertEqual(response.context['total_resultados'], 2)
        imovel = Imovel.objects.get(titulo='Apartamento central')
        self.assertContains(response, reverse('imovelpublico', args=[imovel.id]))

    def test_busca_filtra_por_bairro_tipo_preco_e_quartos(self):
        response = self.client.get(
            reverse('index'),
            {
                'bairro': Imovel.Bairro.EFAPI,
                'tipo_imovel': Imovel.TipoImovel.CASA,
                'preco_max': '3500',
                'quartos_min': '3',
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Casa espacosa na Efapi')
        self.assertNotContains(response, 'Apartamento central')
        self.assertEqual(list(response.context['imoveis'])[0].bairro, Imovel.Bairro.EFAPI)
        self.assertEqual(response.context['filtros_aplicados'], 4)

    def test_busca_sem_resultados_exibe_estado_vazio(self):
        response = self.client.get(
            reverse('index'),
            {
                'bairro': Imovel.Bairro.CENTRO,
                'tipo_imovel': Imovel.TipoImovel.CASA,
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Nenhum imovel encontrado com esses filtros')
        self.assertEqual(response.context['total_resultados'], 0)
