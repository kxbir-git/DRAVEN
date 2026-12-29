"""DRF API views for cart operations."""
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from products.models import Product

from .models import CartItem
from .serializers import CartItemSerializer, CartSerializer
from .utils import get_or_create_cart


class CartDetailAPIView(APIView):
    """Retrieve the current user's or session's cart."""

    permission_classes = [AllowAny]

    def get(self, request):
        cart = get_or_create_cart(request, create=True)
        return Response(CartSerializer(cart).data)


class CartItemCreateAPIView(APIView):
    """Add an item to the cart (POST /api/cart/items/)."""

    permission_classes = [AllowAny]

    def post(self, request):
        cart = get_or_create_cart(request, create=True)
        serializer = CartItemSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        product: Product = serializer.validated_data["product"]
        quantity = max(1, int(serializer.validated_data.get("quantity", 1)))
        size = serializer.validated_data.get("size") or (product.sizes[0] if product.sizes else "M")
        color = serializer.validated_data.get("color") or (
            product.color_options[0]["name"] if product.color_options else "Jet Black"
        )

        if product.stock <= 0:
            return Response(
                {"detail": "This item is currently sold out."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        item, created = CartItem.objects.get_or_create(
            cart=cart,
            product=product,
            size=size,
            color=color,
            defaults={"quantity": min(quantity, product.stock)},
        )
        if not created:
            item.quantity = min(item.quantity + quantity, product.stock)
            item.save(update_fields=["quantity", "updated_at"])

        return Response(CartSerializer(cart).data, status=status.HTTP_201_CREATED)


class CartItemDetailAPIView(APIView):
    """Update quantity or remove a cart item (PATCH / DELETE /api/cart/items/{id}/)."""

    permission_classes = [AllowAny]

    def _get_item(self, request, pk):
        cart = get_or_create_cart(request, create=True)
        return get_object_or_404(CartItem, pk=pk, cart=cart), cart

    def patch(self, request, pk):
        item, cart = self._get_item(request, pk)
        raw_qty = request.data.get("quantity")
        try:
            quantity = int(raw_qty)
        except (TypeError, ValueError):
            return Response({"detail": "Invalid quantity."}, status=status.HTTP_400_BAD_REQUEST)

        if quantity <= 0:
            item.delete()
        else:
            item.quantity = min(quantity, max(1, item.product.stock))
            item.save(update_fields=["quantity", "updated_at"])

        return Response(CartSerializer(cart).data)

    def delete(self, request, pk):
        item, cart = self._get_item(request, pk)
        item.delete()
        return Response(CartSerializer(cart).data, status=status.HTTP_200_OK)
