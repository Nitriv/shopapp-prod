from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.urls import reverse

class Product(models.Model):
    name = models.CharField(max_length=100, verbose_name="Название")
    description = models.TextField(blank=True, verbose_name="Описание")
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        verbose_name="Цена"
    )
    
    discount = models.PositiveSmallIntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        verbose_name="Скидка")

    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    archived = models.BooleanField(default=False, verbose_name="В архиве")

    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='products',
        verbose_name="Создатель"
    )

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('product_detail', kwargs={'pk': self.pk})


class Order(models.Model):
    delivery_address = models.TextField(verbose_name="Адрес доставки")
    promo_code = models.CharField(max_length=20, blank=True, verbose_name="Промокод")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")

    # ForeignKey — связь с пользователем (Один ко многим)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="orders")

    # ManyToManyField — связь с продуктами (Многие ко многим)
    products = models.ManyToManyField(Product, related_name="orders")

    def __str__(self):
        return f"Заказ №{self.id} для {self.user.username}"