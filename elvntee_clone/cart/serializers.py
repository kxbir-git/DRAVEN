"""DRF serializers for shopping cart."""
from django.conf import settings
from rest_framework import serializers

from products.models import Product

from .models import Cart, CartItem


class CartItemSerializer(serializers.ModelSerializer):
    product_id = serializers.PrimaryKeyRelatedField(
        queryset=Product.objects.filter(is_active=True),
        source="product",
        write_only=True,
    )
    product_title = serializers.CharField(source="product.title", read_only=True)
    product_slug = serializers.CharField(source="product.slug", read_only=True)
    product_price = serializers.DecimalField(
        source="product.price", max_digits=10, decimal_places=2, read_only=True
    )
    product_image = serializers.CharField(source="product.primary_image_url", read_only=True)
    line_total = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)

    class Meta:
        model = CartItem
        fields = [
            "id",
            "product_id",
            "product_title",
            "product_slug",
            "product_price",
            "product_image",
            "quantity",
            "size",
            "color",
            "line_total",
        ]


class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)
    subtotal = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    shipping_cost = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    grand_total = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    total_items = serializers.IntegerField(read_only=True)
    free_shipping_threshold = serializers.SerializerMethodField()
    remaining_for_free_shipping = serializers.SerializerMethodField()

    class Meta:
        model = Cart
        fields = [
            "id",
            "items",
            "total_items",
            "subtotal",
            "shipping_cost",
            "grand_total",
            "free_shipping_threshold",
            "remaining_for_free_shipping",
        ]

    def get_free_shipping_threshold(self, obj):
        return settings.FREE_SHIPPING_THRESHOLD

    def get_remaining_for_free_shipping(self, obj):
        return max(0, settings.FREE_SHIPPING_THRESHOLD - float(obj.subtotal))
