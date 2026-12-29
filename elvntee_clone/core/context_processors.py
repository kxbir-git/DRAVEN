"""Global template context processors for ELVN.TEE storefront."""
from django.conf import settings

from cart.utils import get_or_create_cart
from products.models import Collection


def store_context(request):
    """Inject store settings, navigation collections, and cart summary."""
    cart = get_or_create_cart(request, create=False)
    cart_items = list(cart.items.select_related("product")) if cart else []
    cart_count = sum(item.quantity for item in cart_items)
    cart_subtotal = sum(item.line_total for item in cart_items)
    threshold = settings.FREE_SHIPPING_THRESHOLD
    remaining_for_free_shipping = max(0, threshold - float(cart_subtotal))

    return {
        "CURRENCY_SYMBOL": settings.CURRENCY_SYMBOL,
        "FREE_SHIPPING_THRESHOLD": threshold,
        "STRIPE_PUBLIC_KEY": settings.STRIPE_PUBLIC_KEY,
        "nav_collections": Collection.objects.filter(is_featured=True).order_by("display_order", "name")[:6],
        "cart_obj": cart,
        "cart_items": cart_items,
        "cart_count": cart_count,
        "cart_subtotal": cart_subtotal,
        "remaining_for_free_shipping": remaining_for_free_shipping,
    }
