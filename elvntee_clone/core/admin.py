"""Admin site customization and sales dashboard metrics."""
from django.contrib import admin
from django.db.models import Sum
from django.utils import timezone

from orders.models import Order
from products.models import Product

admin.site.site_header = "DRAVEN Administration"
admin.site.site_title = "DRAVEN Admin"
admin.site.index_title = "Storefront & Operations Dashboard"

_original_index = admin.site.index


def elvntee_admin_index(request, extra_context=None):
    """Inject sales metrics and low-stock alerts into the Django admin index."""
    now = timezone.now()
    last_30_days = now - timezone.timedelta(days=30)

    total_orders = Order.objects.count()
    paid_orders = Order.objects.filter(payment_status=Order.PaymentStatus.PAID)
    total_revenue = paid_orders.aggregate(total=Sum("total"))["total"] or 0
    recent_orders_count = Order.objects.filter(created_at__gte=last_30_days).count()
    low_stock_products = Product.objects.filter(is_active=True, stock__lte=10).order_by("stock")[:8]
    recent_orders = Order.objects.order_by("-created_at")[:5]

    metrics = {
        "total_orders": total_orders,
        "total_revenue": total_revenue,
        "recent_orders_count": recent_orders_count,
        "low_stock_count": Product.objects.filter(is_active=True, stock__lte=10).count(),
        "low_stock_products": low_stock_products,
        "recent_orders": recent_orders,
    }
    merged_context = {**(extra_context or {}), "dashboard_metrics": metrics}
    return _original_index(request, extra_context=merged_context)


admin.site.index = elvntee_admin_index
