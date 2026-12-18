from django.core.management.base import BaseCommand
from shopapp.models import Product


class Command(BaseCommand):
    help = 'Создает тестовые продукты'

    def handle(self, *args, **options):
        products_data = [
            {"name": "Ноутбук", "price": 55000.00, "description": "Мощный игровой"},
            {"name": "Смартфон", "price": 30000.00, "description": "Флагман"},
            {"name": "Наушники", "price": 5000.00, "description": "Беспроводные"}
        ]

        for data in products_data:
            product, created = Product.objects.get_or_create(
                name=data["name"],
                defaults={"price": data["price"], "description": data["description"]}
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Создан продукт: {product.name}'))
            else:
                self.stdout.write(self.style.WARNING(f'Продукт уже существует: {product.name}'))