"""API URL routes for products."""
from rest_framework.routers import DefaultRouter

from .api_views import CollectionViewSet, ProductViewSet

router = DefaultRouter()
router.register("products", ProductViewSet, basename="api-product")
router.register("collections", CollectionViewSet, basename="api-collection")

urlpatterns = router.urls
