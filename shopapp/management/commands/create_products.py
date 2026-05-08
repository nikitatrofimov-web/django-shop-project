from django.core.management.base import BaseCommand
from shopapp.models import Product


class Command(BaseCommand):
    def handle(self, *args, **options):
        products_data = [
            ('iPhone 15', 'Смартфон Apple', 899.99, 10),
            ('MacBook Air', 'Ноутбук Apple', 1299.99, 5),
            ('AirPods Pro', 'Беспроводные наушники', 249.99, 20),
        ]

        for name, desc, price, stock in products_data:
            Product.objects.get_or_create(
                name=name,
                defaults={'description': desc, 'price': price, 'stock': stock}
            )
        self.stdout.write(self.style.SUCCESS('Продукты созданы'))
