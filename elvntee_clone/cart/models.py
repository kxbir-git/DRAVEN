"""Shopping cart and cart item models."""
from decimal import Decimal

from django.conf import settings
from django.db import models

from core.models import TimeStampedModel
from products.models import Product


class Cart(TimeStampedModel):
    """Persistent cart linked to an authenticated user or anonymous session."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="carts",
    )
    session_key = models.CharField(max_length=40, null=True, blank=True, db_index=True)

    def __str__(self):
        owner = self.user.username if self.user else f"session:{self.session_key}"
        return f"Cart({owner})"

    @property
    def total_items(self):
        return sum(item.quantity for item in self.items.all())

    @property
    def subtotal(self):
        return sum((item.line_total for item in self.items.select_related("product")), Decimal("0.00"))

    @property
    def shipping_cost(self):
        if self.subtotal == Decimal("0.00"):
            return Decimal("0.00")
        if self.subtotal >= Decimal(str(settings.FREE_SHIPPING_THRESHOLD)):
            return Decimal("0.00")
        return Decimal("149.00")

    @property
    def grand_total(self):
        return self.subtotal + self.shipping_cost


class CartItem(TimeStampedModel):
    """Single SKU variant line item inside a Cart."""

    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    size = models.CharField(max_length=16, default="M")
    color = models.CharField(max_length=32, default="Jet Black")

    class Meta:
        unique_together = ("cart", "product", "size", "color")
        ordering = ["created_at"]

    @property
    def line_total(self):
        return self.product.price * self.quantity

    def __str__(self):
        return f"{self.quantity}x {self.product.title} ({self.size}, {self.color})"
