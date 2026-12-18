from django.urls import path, include
from . import views
from rest_framework.routers import DefaultRouter
from .api_views import ProductViewSet, OrderViewSet
from .views import LatestProductsFeed

router = DefaultRouter()
router.register(r'products', ProductViewSet)
router.register(r'orders', OrderViewSet)
urlpatterns = [
    path('', views.shop_index, name='shop_index'),

    # === ПРОДУКТЫ ===
    path('products/', views.ProductListView.as_view(), name='products_list'),
    path('products/<int:pk>/', views.ProductDetailView.as_view(), name='product_detail'),
    path('products/create/', views.ProductCreateView.as_view(), name='product_create'),
    path('products/<int:pk>/update/', views.ProductUpdateView.as_view(), name='product_update'),
    path('products/<int:pk>/archive/', views.ProductArchiveView.as_view(), name='product_archive'),

    path('products/latest/feed/', LatestProductsFeed(), name='products_feed'),

    # === ЗАКАЗЫ ===
    path('orders/', views.OrderListView.as_view(), name='orders_list'),
    path('orders/<int:pk>/', views.OrderDetailView.as_view(), name='order_detail'),
    path('orders/create/', views.OrderCreateView.as_view(), name='order_create'),
    path('orders/<int:pk>/update/', views.OrderUpdateView.as_view(), name='order_update'),
    path('orders/<int:pk>/delete/', views.OrderDeleteView.as_view(), name='order_delete'),
    path('orders/export/', views.OrdersExportView.as_view(), name='orders_export'),

    # Загрузка файла
    path('upload/', views.upload_file_view, name='upload_file'),

    # Подключаем URL-адреса API (они будут доступны по /shop/api/products/ и /shop/api/orders/)
    path('api/', include(router.urls)),
]