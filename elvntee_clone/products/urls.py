"""Web URL routes for products and collections."""
from django.urls import path

from . import views

app_name = "products"

urlpatterns = [
    path("", views.collection_list, name="shop_all"),
    path("product/<slug:slug>/", views.product_detail, name="product_detail"),
    path("<slug:slug>/", views.collection_list, name="collection_detail"),
]
