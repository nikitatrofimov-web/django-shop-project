from django.core.management.base import BaseCommand
from shopapp.models import Order, Product
from django.contrib.auth.models import User


class Command(BaseCommand):
    def handle(self, *args, **options):
        products = Product.objects.all()
        users = User.objects.all()

        for i in range(3):
            order = Order.objects.create(
                customer_name=f'Клиент {i + 1}',
                address=f'Адрес {i + 1}',
                user=users[0]
            )
            order.products.set(products[:2])  # Первые 2 продукта
        self.stdout.write(self.style.SUCCESS('Заказы созданы'))
