from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User, Permission
from .models import Order, Product


class OrderDetailViewTestCase(TestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.user = User.objects.create_user(username="test_viewer", password="password123")
        permission = Permission.objects.get(codename="view_order", content_type__app_label="shopapp")
        cls.user.user_permissions.add(permission)

    @classmethod
    def tearDownClass(cls):
        cls.user.delete()
        super().tearDownClass()

    def setUp(self):
        self.client.login(username="test_viewer", password="password123")
        self.order = Order.objects.create(
            customer_name="Иван Иванов",
            address="ул. Пушкина, д. Колотушкина",
            user=self.user,
            promocode="WINTER2024"
        )

    def tearDown(self):
        self.order.delete()

    def test_order_details(self):
        url = reverse("shopapp:order_details", kwargs={"pk": self.order.pk})
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.order.address)
        self.assertContains(response, self.order.promocode)

        context_order = response.context["object"]
        self.assertEqual(context_order.pk, self.order.pk)


class OrdersExportTestCase(TestCase):
    fixtures = ["users.json", "products.json", "orders.json"]

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.staff_user = User.objects.create_user(
            username="staff_user", password="password123", is_staff=True
        )

    @classmethod
    def tearDownClass(cls):
        cls.staff_user.delete()
        super().tearDownClass()

    def setUp(self):
        self.client.login(username="staff_user", password="password123")

    def test_export_orders(self):
        url = reverse("shopapp:orders_export")
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        response_data = response.json()
        orders = Order.objects.order_by('id').prefetch_related('products')

        expected_data = [
            {
                "id": order.id,
                "address": order.address,
                "promocode": order.promocode,
                "user_id": order.user_id,
                "products": [product.id for product in order.products.all()],
            }
            for order in orders
        ]

        self.assertEqual(response_data["orders"], expected_data)