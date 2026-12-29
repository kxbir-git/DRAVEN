"""Web views for checkout, confirmation, and order history."""
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from cart.utils import get_or_create_cart

from .models import Order


def checkout_view(request):
    """Render the multi-step checkout page (Shipping -> Payment -> Review)."""
    cart = get_or_create_cart(request, create=False)
    if not cart or not cart.items.exists():
        return redirect("products:shop_all")
    return render(request, "orders/checkout.html", {"cart": cart})


def order_confirmation_view(request, order_number):
    """Render order confirmation page after successful checkout."""
    order = get_object_or_404(Order.objects.prefetch_related("items"), order_number=order_number)
    return render(request, "orders/confirmation.html", {"order": order})


@login_required
def order_history_view(request):
    """Render authenticated user's past orders."""
    orders = Order.objects.filter(user=request.user).prefetch_related("items")
    return render(request, "orders/history.html", {"orders": orders})
