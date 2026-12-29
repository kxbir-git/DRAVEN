"""Web views for cart page."""
from django.shortcuts import render

from .utils import get_or_create_cart


def cart_page(request):
    """Render full-page cart fallback."""
    cart = get_or_create_cart(request, create=True)
    return render(request, "cart/cart_page.html", {"cart": cart})
