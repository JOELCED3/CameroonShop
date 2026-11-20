from django.contrib import admin
from .models import Category, Product, ProductVariant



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
