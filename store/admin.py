from .models import Payment
from .models import Order, OrderItem
from django.contrib import admin
from .models import Category, Product, ProductVariant







@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):

    list_display = ("name", "slug", "is_active")

    search_fields = ("name",)

    list_filter = ("is_active",)

    prepopulated_fields = {"slug": ("name",)}


class ProductVariantInline(admin.TabularInline):

    model = ProductVariant

    extra = 1


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "category",
        "price",
        "available_stock",
        "is_active",
        "is_featured",
    )

    list_filter = (
        "category",
        "is_active",
        "is_featured",
    )

    search_fields = ("name", "description")

    inlines = [ProductVariantInline]


@admin.register(ProductVariant)
class ProductVariantAdmin(admin.ModelAdmin):

    list_display = (
        "product",
        "size",
        "color",
        "sku",
        "stock",
    )

    search_fields = ("product__name", "sku")

    list_filter = ("size", "color")

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = (
        "product_name",
        "size",
        "color",
        "unit_price",
        "quantity",
    )


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        "order_number",
        "customer",
        "total",
        "status",
        "payment_status",
        "created_at",
    )

    list_filter = (
        "status",
        "payment_status",
        "created_at",
    )

    search_fields = (
        "order_number",
        "customer__username",
        "phone",
    )

    readonly_fields = (
        "order_number",
        "customer",
        "total",
        "created_at",
    )

    inlines = [OrderItemInline]
@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = (
        "order",
        "operator",
        "phone",
        "amount",
        "status",
        "created_at",
    )

    list_filter = ("operator", "status", "created_at")

    search_fields = (
        "phone",
        "provider_reference",
        "order__order_number",
    )

    readonly_fields = (
        "external_reference",
        "provider_reference",
        "created_at",
        "updated_at",
    )
