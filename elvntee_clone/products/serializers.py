"""DRF serializers for products and collections."""
from rest_framework import serializers

from .models import Collection, Product


class CollectionSerializer(serializers.ModelSerializer):
    product_count = serializers.IntegerField(source="products.count", read_only=True)

    class Meta:
        model = Collection
        fields = ["id", "name", "slug", "description", "image", "is_featured", "product_count"]


class ProductSerializer(serializers.ModelSerializer):
    primary_image_url = serializers.ReadOnlyField()
    secondary_image_url = serializers.ReadOnlyField()
    all_image_urls = serializers.ReadOnlyField()
    discount_percentage = serializers.ReadOnlyField()
    in_stock = serializers.ReadOnlyField()
    color_options = serializers.ReadOnlyField()
    collections = serializers.SlugRelatedField(many=True, read_only=True, slug_field="slug")

    class Meta:
        model = Product
        fields = [
            "id",
            "title",
            "slug",
            "description",
            "fabric_care",
            "price",
            "original_price",
            "discount_percentage",
            "category",
            "sizes",
            "colors",
            "color_options",
            "primary_image_url",
            "secondary_image_url",
            "all_image_urls",
            "stock",
            "in_stock",
            "is_active",
            "is_new_arrival",
            "is_best_seller",
            "badge_text",
            "badge_color",
            "collections",
        ]
