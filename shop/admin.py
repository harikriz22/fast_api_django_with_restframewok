# Show our tables in the Django admin page: http://127.0.0.1:8000/admin/

from django.contrib import admin

from shop.models import Cart, CartItem, Category, Order, OrderItem, Product


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ["id", "name", "category", "price", "stock"]  # columns
    list_filter = ["category"]  # filter box on the right side
    search_fields = ["name"]


class OrderItemInline(admin.TabularInline):
    # Show the items inside the order page.
    model = OrderItem
    extra = 0


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ["id", "user", "total", "created_at"]
    inlines = [OrderItemInline]


admin.site.register([Category, Cart, CartItem])
