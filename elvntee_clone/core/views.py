"""Core storefront views."""
from django.http import JsonResponse
from django.shortcuts import render

from products.models import Collection, Product


def home(request):
    """Render the ELVN.TEE homepage with hero, new arrivals, best sellers, and brand story."""
    new_arrivals = Product.objects.filter(is_active=True, is_new_arrival=True).order_by("-created_at")[:8]
    if not new_arrivals.exists():
        new_arrivals = Product.objects.filter(is_active=True).order_by("-created_at")[:8]

    best_sellers = Product.objects.filter(is_active=True, is_best_seller=True).order_by("-created_at")[:8]
    if not best_sellers.exists():
        best_sellers = Product.objects.filter(is_active=True).order_by("price")[:8]

    collections = Collection.objects.filter(is_featured=True).order_by("display_order", "name")[:4]

    return render(
        request,
        "core/home.html",
        {
            "new_arrivals": new_arrivals,
            "best_sellers": best_sellers,
            "collections": collections,
        },
    )


def health_check(request):
    """Lightweight health check endpoint for container/load-balancer probes."""
    return JsonResponse({"status": "ok", "service": "elvntee"})
