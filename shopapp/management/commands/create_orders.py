from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from shopapp.models import Order, Product


class Command(BaseCommand):
    help = 'Создает тестовые заказы и связывает их с продуктами'

    def handle(self, *args, **options):
        # Берем первого суперпользователя (или любого другого)
        user = User.objects.first()
        if not user:
            self.stdout.write(self.style.ERROR('Сначала создайте пользователя!'))
            return

        order, created = Order.objects.get_or_create(
            delivery_address="ул. Ленина, д. 1",
            promo_code="SALE10",
            user=user
        )

        if created:
            # Связываем заказ с первыми двумя продуктами из базы
            products = Product.objects.all()[:2]
            order.products.set(products)
            self.stdout.write(self.style.SUCCESS(f'Создан заказ №{order.id} с {products.count()} продуктами'))
        else:
            self.stdout.write(self.style.WARNING('Заказ уже существует'))