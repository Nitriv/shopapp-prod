from django.test import TestCase, Client
from django.contrib.auth.models import User, Permission
from django.urls import reverse
from .models import Order


class OrderDetailViewTestCase(TestCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # 1. Создаем пользователя
        cls.user = User.objects.create_user(username='test_user', password='password123')
        # 2. Выдаем разрешение view_order
        permission = Permission.objects.get(codename='view_order')
        cls.user.user_permissions.add(permission)

    @classmethod
    def tearDownClass(cls):
        # 3. Удаляем пользователя
        cls.user.delete()
        super().tearDownClass()

    def setUp(self):
        # 4. Логиним пользователя
        self.client = Client()
        self.client.login(username='test_user', password='password123')

        # 5. Создаем заказ для теста
        self.order = Order.objects.create(
            delivery_address="ул. Пушкина, д. 10",
            promo_code="PROMO2026",
            user=self.user
        )

    def tearDown(self):
        # 6. Удаляем заказ
        self.order.delete()

    def test_order_details(self):
        # Получаем URL по имени маршрута
        url = reverse('order_detail', kwargs={'pk': self.order.pk})
        response = self.client.get(url)

        # Проверяем статус
        self.assertEqual(response.status_code, 200)

        # Проверяем наличие адреса и промокода в теле ответа
        self.assertIn("ул. Пушкина, д. 10", response.content.decode('utf-8'))
        self.assertIn("PROMO2026", response.content.decode('utf-8'))

        # Проверяем контекст (что в контексте лежит именно наш заказ)
        self.assertEqual(response.context['object'].pk, self.order.pk)


class OrdersExportTestCase(TestCase):
    # Подключаем созданную фикстуру
    fixtures = ['test_orders.json']

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # Создаем staff-пользователя для доступа к экспорту
        cls.staff_user = User.objects.create_user(username='staff_user', password='password123')
        cls.staff_user.is_staff = True
        cls.staff_user.save()

    @classmethod
    def tearDownClass(cls):
        cls.staff_user.delete()
        super().tearDownClass()

    def setUp(self):
        # Логиним staff-пользователя
        self.client = Client()
        self.client.login(username='staff_user', password='password123')

    def test_orders_export(self):
        url = reverse('orders_export')
        response = self.client.get(url)

        # 1. Проверяем статус
        self.assertEqual(response.status_code, 200)

        # 2. Получаем JSON данные
        data = response.json()

        # 3. Проверяем структуру
        self.assertIn('orders', data)
        self.assertGreater(len(data['orders']), 0, "Список заказов не должен быть пустым")

        # 4. Проверяем формат первого заказа
        first_order = data['orders'][0]
        self.assertIn('id', first_order)
        self.assertIn('delivery_address', first_order)
        self.assertIn('promo_code', first_order)
        self.assertIn('user_id', first_order)
        self.assertIn('products', first_order)
        self.assertIsInstance(first_order['products'], list)