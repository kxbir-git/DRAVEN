"""Admin configuration for orders."""
from django.contrib import admin

from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ("product", "product_title", "size", "color", "quantity", "price")


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        "order_number",
        "full_name",
        "email",
        "total",
        "status",
        "payment_method",
        "payment_status",
        "created_at",
    )
    list_filter = ("status", "payment_status", "payment_method", "created_at")
    search_fields = ("order_number", "full_name", "email", "phone")
    list_editable = ("status", "payment_status")
    readonly_fields = ("order_number", "subtotal", "shipping_cost", "total", "payment_intent_id")
    inlines = [OrderItemInline]
