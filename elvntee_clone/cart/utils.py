"""Cart resolution and session-to-user merge helpers."""
from .models import Cart, CartItem


def _ensure_session_key(request):
    if not request.session.session_key:
        request.session.create()
    return request.session.session_key


def get_or_create_cart(request, create=True):
    """Return the active Cart for the current user or session."""
    if request.user.is_authenticated:
        cart = Cart.objects.filter(user=request.user).order_by("-updated_at").first()
        if cart is None and create:
            cart = Cart.objects.create(user=request.user)
        return cart

    session_key = request.session.session_key
    if not session_key:
        if not create:
            return None
        session_key = _ensure_session_key(request)

    cart = Cart.objects.filter(session_key=session_key, user__isnull=True).order_by("-updated_at").first()
    if cart is None and create:
        cart = Cart.objects.create(session_key=session_key)
    return cart


def merge_session_cart_to_user(request, user):
    """Merge an anonymous session cart into the authenticated user's cart on login."""
    session_key = request.session.session_key
    if not session_key:
        return

    anon_cart = Cart.objects.filter(session_key=session_key, user__isnull=True).first()
    if not anon_cart:
        return

    user_cart, _ = Cart.objects.get_or_create(user=user)
    for item in anon_cart.items.select_related("product"):
        existing = CartItem.objects.filter(
            cart=user_cart,
            product=item.product,
            size=item.size,
            color=item.color,
        ).first()
        if existing:
            existing.quantity = min(existing.quantity + item.quantity, max(1, item.product.stock))
            existing.save(update_fields=["quantity", "updated_at"])
        else:
            item.cart = user_cart
            item.save(update_fields=["cart", "updated_at"])

    anon_cart.delete()
