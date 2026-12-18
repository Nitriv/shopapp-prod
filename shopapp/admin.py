import csv
import io

from django.contrib import admin, messages
from django.shortcuts import redirect, render
from django.urls import path

from .forms import ImportForm
from .models import Order, Product


# =============== INLINE ДЛЯ СВЯЗИ MANY-TO-MANY ===============
class OrderInline(admin.TabularInline):
    model = Order.products.through
    extra = 1


# =============== НАСТРОЙКА АДМИНКИ ДЛЯ PRODUCT ===============
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "price", "discount", "archived", "created_by")
    search_fields = ("name", "price")
    inlines = [OrderInline]

    fieldsets = (
        (
            None,
            {
                "fields": ("name", "description", "created_by"),
            },
        ),
        (
            "Цена",
            {
                "fields": ("price", "discount"),
            },
        ),
        (
            "Дополнительные опции",
            {
                "fields": ("archived",),
                "classes": ("collapse",),
            },
        ),
    )

    actions = ["archive_products"]

    @admin.action(description="Архивировать выбранные продукты")
    def archive_products(self, request, queryset):
        updated_count = queryset.update(archived=True)
        self.message_user(
            request,
            f"Успешно архивировано продуктов: {updated_count}",
            level=messages.SUCCESS,
        )


# =============== НАСТРОЙКА АДМИНКИ ДЛЯ ORDER + ИМПОРТ CSV ===============
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "delivery_address", "promo_code", "created_at")
    search_fields = ("delivery_address", "user__username")
    list_filter = ("created_at",)
    change_list_template = "shopapp/orders_changelist.html"

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path(
                "import-csv/",
                self.admin_site.admin_view(self.import_csv),
                name="orders_import_csv",
            ),
        ]
        return custom_urls + urls

    def import_csv(self, request):
        if request.method == "POST":
            form = ImportForm(request.POST, request.FILES)
            if form.is_valid():
                csv_file = request.FILES["file"]
                data = csv_file.read().decode("utf-8")
                reader = csv.DictReader(io.StringIO(data))

                imported = 0
                for row in reader:
                    try:
                        product_ids = [
                            int(p.strip())
                            for p in row.get("products", "").split(";")
                            if p.strip()
                        ]
                        products = Product.objects.filter(id__in=product_ids)

                        order = Order.objects.create(
                            delivery_address=row["delivery_address"].strip(),
                            promo_code=row.get("promo_code", "").strip(),
                            user_id=int(row["user_id"]),
                        )
                        order.products.set(products)
                        imported += 1
                    except Exception as e:
                        self.message_user(
                            request,
                            f'Ошибка в строке "{row}": {e}',
                            level=messages.ERROR,
                        )

                self.message_user(
                    request,
                    f"Импортировано заказов: {imported}",
                    level=messages.SUCCESS,
                )
                return redirect("../")

        else:
            form = ImportForm()

        context = {
            "form": form,
            "title": "Импорт заказов из CSV",
            "opts": self.model._meta,
        }
        return render(request, "admin/csv_form.html", context)