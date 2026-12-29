"""DRF API views for products and collections."""
from django_filters import rest_framework as filters
from rest_framework import viewsets

from .models import Collection, Product
from .serializers import CollectionSerializer, ProductSerializer


class ProductFilter(filters.FilterSet):
    min_price = filters.NumberFilter(field_name="price", lookup_expr="gte")
    max_price = filters.NumberFilter(field_name="price", lookup_expr="lte")
    in_stock = filters.BooleanFilter(method="filter_in_stock")
    collection = filters.CharFilter(field_name="collections__slug", lookup_expr="exact")

    class Meta:
        model = Product
        fields = ["category", "is_new_arrival", "is_best_seller", "collection"]

    def filter_in_stock(self, queryset, name, value):
        if value:
            return queryset.filter(stock__gt=0)
        return queryset


class ProductViewSet(viewsets.ReadOnlyModelViewSet):
    """Read-only API endpoint for browsing and searching products."""

    queryset = Product.objects.filter(is_active=True).prefetch_related("collections")
    serializer_class = ProductSerializer
    lookup_field = "slug"
    filterset_class = ProductFilter
    search_fields = ["title", "description", "category"]
    ordering_fields = ["price", "created_at", "title"]
    ordering = ["-created_at"]


class CollectionViewSet(viewsets.ReadOnlyModelViewSet):
    """Read-only API endpoint for collections."""

    queryset = Collection.objects.all()
    serializer_class = CollectionSerializer
    lookup_field = "slug"
