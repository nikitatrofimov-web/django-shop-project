from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views
from .views import ProductViewSet, OrderViewSet, UserOrdersListView, UserOrdersExportView

app_name = 'shopapp'


router = DefaultRouter()
router.register(r'products', ProductViewSet)
router.register(r'orders', OrderViewSet)

urlpatterns = [
    path('', views.index, name='index'),
    path('upload/', views.upload_file, name='upload_file'),
    path("products/latest/feed/", views.LatestProductsFeed(), name="products_feed"),

    # Продукты
    path('products/', views.ProductListView.as_view(), name='products_list'),
    path('products/create/', views.ProductCreateView.as_view(), name='create_product'),
    path('products/<int:pk>/', views.ProductDetailView.as_view(), name='product_details'),
    path('products/<int:pk>/update/', views.ProductUpdateView.as_view(), name='product_update'),
    path('products/<int:pk>/archive/', views.ProductArchiveView.as_view(), name='product_archive'),

    # Заказы
    path('orders/', views.OrderListView.as_view(), name='orders_list'),
    path('orders/create/', views.OrderCreateView.as_view(), name='create_order'),
    path('orders/<int:pk>/', views.OrderDetailView.as_view(), name='order_details'),
    path('orders/<int:pk>/update/', views.OrderUpdateView.as_view(), name='order_update'),
    path('orders/<int:pk>/confirm-delete/', views.OrderDeleteView.as_view(), name='order_delete'),
    path('orders/export/', views.OrdersExportView.as_view(), name='orders_export'),
    path('users/<int:user_id>/orders/', UserOrdersListView.as_view(), name='user_orders'),

    # Endpoint для экспорта JSON
    path('users/<int:user_id>/orders/export/', UserOrdersExportView.as_view(), name='user_orders_export'),


    path('api/', include(router.urls)),
]