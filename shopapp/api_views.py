from rest_framework import viewsets, filters
from django_filters.rest_framework import DjangoFilterBackend
from .models import Product, Order
from .serializers import ProductSerializer, OrderSerializer


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer

    # Правила поиска (SearchFilter) и сортировки (OrderingFilter)
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]

    # По каким полям можно искать текст через параметр ?search=
    search_fields = ['name', 'description']

    # По каким полям можно сортировать через параметр ?ordering=
    ordering_fields = ['price', 'created_at', 'name']


class OrderViewSet(viewsets.ModelViewSet):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer

    # Правила фильтрации (DjangoFilterBackend) и сортировки (OrderingFilter)
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]

    # По каким полям можно делать точный фильтр (например, ?user=1 или ?products=2)
    filterset_fields = ['user', 'products']

    # По каким полям можно сортировать
    ordering_fields = ['created_at', 'delivery_address']