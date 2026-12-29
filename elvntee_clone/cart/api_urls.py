"""API URL routes for cart."""
from django.urls import path

from .api_views import CartDetailAPIView, CartItemCreateAPIView, CartItemDetailAPIView

urlpatterns = [
    path("", CartDetailAPIView.as_view(), name="api-cart-detail"),
    path("items/", CartItemCreateAPIView.as_view(), name="api-cart-item-create"),
    path("items/<int:pk>/", CartItemDetailAPIView.as_view(), name="api-cart-item-detail"),
]
