"""Admin configuration for products and collections."""
from django.contrib import admin

from .models import Collection, Product


@admin.register(Collection)
class CollectionAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "is_featured", "display_order", "created_at")
    list_filter = ("is_featured",)
    search_fields = ("name", "description")
    prepopulated_fields = {"slug": ("name",)}
    list_editable = ("is_featured", "display_order")


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "category",
        "price",
        "original_price",
        "stock",
        "is_active",
        "is_new_arrival",
        "is_best_seller",
    )
    list_filter = ("category", "is_active", "is_new_arrival", "is_best_seller", "collections")
    search_fields = ("title", "description", "slug")
    prepopulated_fields = {"slug": ("title",)}
    list_editable = ("price", "stock", "is_active", "is_new_arrival", "is_best_seller")
    filter_horizontal = ("collections",)
