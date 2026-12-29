"""API URL routes for orders."""
from django.urls import path

from .api_views import (
    CreatePaymentIntentAPIView,
    OrderListCreateAPIView,
    StripeWebhookAPIView,
)

urlpatterns = [
    path("", OrderListCreateAPIView.as_view(), name="api-order-list-create"),
    path("payment-intent/", CreatePaymentIntentAPIView.as_view(), name="api-payment-intent"),
    path("webhook/stripe/", StripeWebhookAPIView.as_view(), name="api-stripe-webhook"),
]
