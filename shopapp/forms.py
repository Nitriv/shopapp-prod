from django import forms
from .models import Product, Order
from django.core.exceptions import ValidationError

class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        # Указываем поля, которые пользователь должен заполнить.
        fields = ['name', 'description', 'price', 'discount']

     # Валидация для поля price
        def clean_price(self):
            price = self.cleaned_data.get('price')
            # Если цена меньше 0
            if price is not None and price < 0:
                raise ValidationError("Стоимость не может быть отрицательной.")
            return price

    # Валидация для поля discount
    def clean_discount(self):
        discount = self.cleaned_data.get('discount')
        # Если скидка меньше 0 или больше 100
        if discount is not None and (discount < 0 or discount > 100):
            raise ValidationError("Скидка должна быть в диапазоне от 0 до 100 процентов.")
        return discount

class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['delivery_address', 'promo_code', 'user', 'products']

class ImportForm(forms.Form):
    file = forms.FileField(
        label='CSV-файл для импорта',
        help_text='Ожидаемые колонки: delivery_address,promo_code,user_id,products'
    )