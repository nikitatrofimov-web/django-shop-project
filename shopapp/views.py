from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin, UserPassesTestMixin
from django.urls import reverse_lazy, reverse
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpRequest, HttpResponse, HttpResponseRedirect, JsonResponse
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.core.files.storage import FileSystemStorage
from django.views import View
from django.contrib.auth.models import User
from django.core.cache import cache

from rest_framework.viewsets import ModelViewSet
from rest_framework.filters import SearchFilter, OrderingFilter
from django_filters.rest_framework import DjangoFilterBackend

from .models import Product, Order
from .forms import ProductForm, OrderForm
from .serializers import ProductSerializer, OrderSerializer
from django.contrib.syndication.views import Feed


def index(request):
    products = [
        {'name': 'Ноутбук', 'price': 59999.99, 'in_stock': True},
        {'name': 'Телефон', 'price': 29999.50, 'in_stock': False},
        {'name': 'Планшет', 'price': 19999.00, 'in_stock': True},
    ]
    context = {'products': products, 'shop_name': 'Мой магазин', 'total_items': len(products)}
    return render(request, 'shopapp/index.html', context)


def upload_file(request: HttpRequest) -> HttpResponse:
    if request.method == "POST" and request.FILES.get("myfile"):
        myfile = request.FILES["myfile"]
        if myfile.size > 1 * 1024 * 1024:
            return HttpResponse("Файл слишком велик!", status=400)
        fs = FileSystemStorage()
        filename = fs.save(myfile.name, myfile)
        return HttpResponse(f"Файл '{filename}' успешно загружен!")
    return render(request, "shopapp/upload.html")



class ProductListView(ListView):
    template_name = "shopapp/products.html"
    context_object_name = "products"

    def get_queryset(self):
        return Product.objects.filter(is_active=True)


class ProductDetailView(DetailView):
    model = Product
    template_name = "shopapp/product-details.html"


class ProductCreateView(PermissionRequiredMixin, CreateView):
    model = Product
    form_class = ProductForm
    template_name = "shopapp/create-product.html"
    success_url = reverse_lazy("shopapp:products_list")
    permission_required = "shopapp.add_product"

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        return super().form_valid(form)


class ProductUpdateView(UserPassesTestMixin, UpdateView):
    model = Product
    form_class = ProductForm
    template_name = "shopapp/product-edit.html"

    def get_success_url(self):
        return reverse("shopapp:product_details", kwargs={"pk": self.object.pk})

    def test_func(self):
        user = self.request.user
        if user.is_superuser:
            return True
        product = self.get_object()
        has_perm = user.has_perm("shopapp.change_product")
        is_author = product.created_by == user
        return has_perm and is_author


class ProductArchiveView(DeleteView):
    model = Product
    template_name = "shopapp/product-confirm-archive.html"
    success_url = reverse_lazy("shopapp:products_list")

    def form_valid(self, form):
        success_url = self.get_success_url()
        self.object.archived = True
        self.object.save()
        return HttpResponseRedirect(success_url)



class OrderListView(LoginRequiredMixin, ListView):
    template_name = "shopapp/orders.html"
    context_object_name = "orders"

    def get_queryset(self):
        return Order.objects.select_related('user').prefetch_related('products')


class OrderDetailView(PermissionRequiredMixin, DetailView):
    permission_required = 'view_order'
    model = Order
    template_name = "shopapp/order-details.html"


class OrderCreateView(CreateView):
    model = Order
    form_class = OrderForm
    template_name = "shopapp/create-order.html"
    success_url = reverse_lazy("shopapp:orders_list")


class OrderUpdateView(UpdateView):
    model = Order
    form_class = OrderForm
    template_name = "shopapp/order-edit.html"

    def get_success_url(self):
        return reverse("shopapp:order_details", kwargs={"pk": self.object.pk})


class OrderDeleteView(DeleteView):
    model = Order
    template_name = "shopapp/order-confirm-delete.html"
    success_url = reverse_lazy("shopapp:orders_list")



class UserOrdersListView(LoginRequiredMixin, ListView):
    template_name = "shopapp/user_orders_list.html"
    context_object_name = "orders"

    def get_queryset(self):
        user_id = self.kwargs.get("user_id")
        self.owner = get_object_or_404(User, pk=user_id)
        return Order.objects.filter(user=self.owner).prefetch_related("products")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["owner"] = self.owner
        return context


class UserOrdersExportView(LoginRequiredMixin, View):
    def get(self, request, user_id):
        cache_key = f"user_orders_export_{user_id}"
        cached_data = cache.get(cache_key)

        if cached_data is not None:
            return JsonResponse(cached_data, safe=False)

        owner = get_object_or_404(User, pk=user_id)
        orders = Order.objects.filter(user=owner).order_by("pk").prefetch_related("products")
        serializer = OrderSerializer(orders, many=True)
        data = serializer.data
        cache.set(cache_key, data, 300)

        return JsonResponse(data, safe=False)


class OrdersExportView(UserPassesTestMixin, View):
    def test_func(self):
        return self.request.user.is_staff

    def get(self, request, *args, **kwargs):
        orders = Order.objects.all().prefetch_related("products")
        orders_data = [
            {
                "id": order.id,
                "address": order.address,
                "promocode": order.promocode,
                "user_id": order.user_id,
                "products": [product.id for product in order.products.all()],
            }
            for order in orders
        ]
        return JsonResponse({"orders": orders_data})


class ProductViewSet(ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'price', 'discount']


class OrderViewSet(ModelViewSet):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_fields = ['delivery_address', 'promocode', 'user']
    ordering_fields = ['created_at', 'user']


class LatestProductsFeed(Feed):
    title = "Shop Products"
    link = "/shop/products/"
    description = "Latest products in our shop"

    def items(self):
        return Product.objects.filter(archived=False).order_by("-created_at")[:10]

    def item_title(self, item):
        return item.name

    def item_description(self, item):
        return item.description[:100]