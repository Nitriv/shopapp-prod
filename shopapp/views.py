from django.shortcuts import render, redirect
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView, View
from django.urls import reverse_lazy
from django.http import HttpResponseBadRequest, HttpResponseRedirect
import os
from .models import Product, Order
from .forms import ProductForm, OrderForm
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import JsonResponse
from django.contrib.auth.mixins import UserPassesTestMixin
from django.contrib.syndication.views import Feed

@login_required
def shop_index(request):
    """Главная страница со ссылками"""
    return render(request, 'shopapp/shop_index.html')

@login_required
def upload_file_view(request):
    if request.method == 'POST':
        uploaded_file = request.FILES.get('my_file')

        # Если файл не прикреплен
        if not uploaded_file:
            return HttpResponseBadRequest("Файл не выбран.")

        # Проверка размера (1 МБ = 1024 * 1024 байт)
        if uploaded_file.size > 1024 * 1024:
            return HttpResponseBadRequest("Ошибка: Размер файла превышает 1 МБ.")

        upload_dir = 'uploads'
        os.makedirs(upload_dir, exist_ok=True)
        file_path = os.path.join(upload_dir, uploaded_file.name)

        # Если всё ок — сохраняем файл на сервер
        with open(file_path, 'wb+') as destination:
            for chunk in uploaded_file.chunks():
                destination.write(chunk)

        return render(request, 'shopapp/upload_file.html', {'success': True})

    return render(request, 'shopapp/upload_file.html')


# ======== ПРОДУКТЫ =============

class ProductListView(LoginRequiredMixin, ListView):
    model = Product
    template_name = 'shopapp/products_list.html'
    context_object_name = 'products'

    def get_queryset(self):
        # Показываем только НЕархивированные продукты
        return Product.objects.filter(archived=False)

class ProductDetailView(LoginRequiredMixin, DetailView):
    model = Product
    template_name = 'shopapp/product_detail.html'

class ProductCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    model = Product
    form_class = ProductForm
    template_name = 'shopapp/product_form.html'
    success_url = reverse_lazy('products_list') # Куда перенаправить после сохранения

    permission_required = 'shopapp.add_product'

    # Привязываем автора к продукту
    def form_valid(self, form):
        form.instance.created_by = self.request.user # Записываем текущего юзера как автора
        return super().form_valid(form)



class ProductUpdateView(LoginRequiredMixin, UpdateView):
    model = Product
    form_class = ProductForm
    template_name = 'shopapp/product_form.html'
    success_url = reverse_lazy('products_list')

    def dispatch(self, request, *args, **kwargs):

        if request.user.is_superuser:
            return super().dispatch(request, *args, **kwargs)

        # Получаем продукт, который пытаются редактировать
        product = self.get_object()

        # Проверяем два условия: есть ли право change_product И является ли он автором
        if request.user.has_perm('shopapp.change_product') and product.created_by == request.user:
            return super().dispatch(request, *args, **kwargs)

        # Во всех остальных случаях — отказываем в доступе (Ошибка 403)
        raise PermissionDenied("У вас нет прав на редактирование этого продукта.")



class ProductArchiveView(LoginRequiredMixin, View):
    """Кастомный View для мягкого удаления (soft delete)"""
    def get(self, request, pk):
        product = Product.objects.get(pk=pk)
        return render(request, 'shopapp/product_confirm_archive.html', {'product': product})

    def post(self, request, pk):
        product = Product.objects.get(pk=pk)
        product.archived = True
        product.save()
        return HttpResponseRedirect(reverse_lazy('products_list'))


class LatestProductsFeed(Feed):
    title = "Последние продукты ShopApp"
    link = reverse_lazy('products_list')
    description = "Свежие продукты в магазине"

    def items(self):
        return Product.objects.filter(archived=False).order_by('-created_at')[:5]

    def item_title(self, item):
        return item.name

    def item_description(self, item):
        return item.description or "Описание отсутствует"

    def item_link(self, item):
        return reverse_lazy('product_detail', kwargs={'pk': item.pk})

# ================= ЗАКАЗЫ =================

class OrderListView(LoginRequiredMixin, ListView):
    model = Order
    template_name = 'shopapp/orders_list.html'
    context_object_name = 'orders'

    def get_queryset(self):
        # Оптимизация: подтягиваем связанного юзера и продукты одним махом
        return Order.objects.select_related('user').prefetch_related('products')

class OrderDetailView(LoginRequiredMixin, DetailView):
    model = Order
    template_name = 'shopapp/order_detail.html'

class OrderCreateView(LoginRequiredMixin, CreateView):
    model = Order
    form_class = OrderForm
    template_name = 'shopapp/order_form.html'
    success_url = reverse_lazy('orders_list')

class OrderUpdateView(LoginRequiredMixin, UpdateView):
    model = Order
    form_class = OrderForm
    template_name = 'shopapp/order_form.html'
    success_url = reverse_lazy('orders_list')

class OrderDeleteView(LoginRequiredMixin, DeleteView):
    """Полное удаление заказа из базы"""
    model = Order
    template_name = 'shopapp/order_confirm_delete.html'
    success_url = reverse_lazy('orders_list')


class OrdersExportView(LoginRequiredMixin, UserPassesTestMixin, View):
    """Экспорт всех заказов в формате JSON (только для персонала)"""

    # Проверка прав (test_func должна вернуть True, чтобы пустить)
    def test_func(self):
        return self.request.user.is_staff

    def get(self, request, *args, **kwargs):
        # Запрашиваем все заказы с оптимизацией
        orders = Order.objects.select_related('user').prefetch_related('products').all()

        # Формируем список словарей
        orders_data = [
            {
                "id": order.pk,
                "delivery_address": order.delivery_address,
                "promo_code": order.promo_code,
                "user_id": order.user.pk,
                "products": [product.pk for product in order.products.all()]
            }
            for order in orders
        ]

        return JsonResponse({"orders": orders_data})
