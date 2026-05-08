import csv
from io import TextIOWrapper
from django.contrib import admin
from django.urls import path
from django.shortcuts import render, redirect
from django.contrib import messages
from .models import Product, Order
from .forms import CSVImportForm


class OrderInline(admin.TabularInline):
    model = Order.products.through
    extra = 0


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = 'pk', 'name', 'description', 'price'
    list_display_links = 'pk', 'name'
    search_fields = 'name', 'description', 'price'
    inlines = [OrderInline]
    def view_on_site(self, obj):
        return obj.get_absolute_url()

    fieldsets = [
        (None, {"fields": ("name", "description")}),
        ("Price options", {"fields": ("price", "discount")}),
        ("Extra options", {
            "fields": ("archived",),
            "classes": ("collapse",),
            "description": "Additional settings for this product",
        }),
    ]


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("pk", "created_at", "user")
    search_fields = ('pk', 'user')
    change_list_template = "shopapp/orders_changelist.html"

    def get_queryset(self, request):
        return Order.objects.select_related("user").prefetch_related("products")

    def get_urls(self):
        urls = super().get_urls()
        new_urls = [
            path("import-csv/", self.import_csv, name="import_orders_csv"),
        ]
        return new_urls + urls

    def import_csv(self, request):
        if request.method == "POST":
            form = CSVImportForm(request.POST, request.FILES)
            if form.is_valid():
                csv_file = TextIOWrapper(request.FILES["csv_file"].file, encoding="utf-8")
                reader = csv.DictReader(csv_file)

                for row in reader:
                    order = Order.objects.create(
                        delivery_address=row.get("delivery_address", "Default Address"),
                        user_id=row.get("user_id"),
                    )
                    p_ids = row.get("products_ids", "").split(",")
                    products = Product.objects.filter(id__in=[p for p in p_ids if p.isdigit()])
                    order.products.set(products)

                self.message_user(request, "Заказы успешно импортированы")
                return redirect("..")

        form = CSVImportForm()
        context = {
            "form": form,
            **self.admin_site.each_context(request),
        }
        return render(request, "admin/csv_form.html", context)