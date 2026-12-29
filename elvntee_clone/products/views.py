"""Server-rendered storefront views for collections and product details."""
from django.db.models import Max, Min, Q
from django.shortcuts import get_object_or_404, render

from .models import Collection, Product


def collection_list(request, slug=None):
    """Render the collection / shop page with sidebar filters and sorting."""
    products = Product.objects.filter(is_active=True).prefetch_related("collections")
    current_collection = None

    if slug:
        current_collection = get_object_or_404(Collection, slug=slug)
        products = products.filter(collections=current_collection)

    # Filter parameters
    category = request.GET.get("category", "").strip()
    min_price = request.GET.get("min_price", "").strip()
    max_price = request.GET.get("max_price", "").strip()
    in_stock = request.GET.get("in_stock", "").strip()
    size = request.GET.get("size", "").strip()
    search_query = request.GET.get("q", "").strip()
    sort_by = request.GET.get("sort", "newest").strip()

    if category:
        products = products.filter(category=category)
    if min_price:
        try:
            products = products.filter(price__gte=float(min_price))
        except ValueError:
            pass
    if max_price:
        try:
            products = products.filter(price__lte=float(max_price))
        except ValueError:
            pass
    if in_stock == "1":
        products = products.filter(stock__gt=0)
    if search_query:
        products = products.filter(Q(title__icontains=search_query) | Q(description__icontains=search_query))

    if size:
        # Filter in Python for cross-DB compatibility (SQLite JSONField contains)
        matching_ids = [p.id for p in products if size in (p.sizes or [])]
        products = products.filter(id__in=matching_ids)

    sort_map = {
        "newest": "-created_at",
        "price_asc": "price",
        "price_desc": "-price",
        "title_asc": "title",
    }
    products = products.order_by(sort_map.get(sort_by, "-created_at"))

    price_bounds = Product.objects.filter(is_active=True).aggregate(
        min_bound=Min("price"), max_bound=Max("price")
    )

    return render(
        request,
        "products/collection_list.html",
        {
            "products": products,
            "current_collection": current_collection,
            "collections": Collection.objects.all(),
            "categories": Product.Category.choices,
            "available_sizes": ["XS", "S", "M", "L", "XL", "XXL"],
            "price_bounds": price_bounds,
            "filters": {
                "category": category,
                "min_price": min_price,
                "max_price": max_price,
                "in_stock": in_stock,
                "size": size,
                "q": search_query,
                "sort": sort_by,
            },
        },
    )


def product_detail(request, slug):
    """Render the product detail page with gallery, size/color picker, and accordions."""
    product = get_object_or_404(Product.objects.prefetch_related("collections"), slug=slug, is_active=True)
    related_products = (
        Product.objects.filter(is_active=True, category=product.category)
        .exclude(id=product.id)
        .order_by("-is_best_seller", "-created_at")[:4]
    )
    return render(
        request,
        "products/product_detail.html",
        {
            "product": product,
            "related_products": related_products,
        },
    )
