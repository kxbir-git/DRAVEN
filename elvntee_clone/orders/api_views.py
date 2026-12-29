"""DRF API views for orders and payment intents."""
import uuid

import stripe
from django.conf import settings
from django.db import transaction
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from cart.utils import get_or_create_cart

from .models import Order, OrderItem
from .serializers import OrderCreateSerializer, OrderSerializer


def _create_order_from_cart(request, validated_data):
    """Create an Order + OrderItems atomically from the active cart."""
    cart = get_or_create_cart(request, create=False)
    if not cart or not cart.items.exists():
        return None, "Your cart is empty."

    with transaction.atomic():
        items = list(cart.items.select_related("product"))
        for item in items:
            if item.product.stock < item.quantity:
                return None, f"Insufficient stock for {item.product.title}."

        subtotal = cart.subtotal
        shipping_cost = cart.shipping_cost
        total = cart.grand_total

        payment_method = validated_data.get("payment_method", Order.PaymentMethod.STRIPE)
        payment_intent_id = validated_data.get("payment_intent_id", "")
        is_cod = payment_method == Order.PaymentMethod.COD

        order = Order.objects.create(
            user=request.user if request.user.is_authenticated else None,
            email=validated_data["email"],
            full_name=validated_data["full_name"],
            phone=validated_data["phone"],
            shipping_address={
                "address_line1": validated_data["address_line1"],
                "address_line2": validated_data.get("address_line2", ""),
                "city": validated_data["city"],
                "state": validated_data["state"],
                "postal_code": validated_data["postal_code"],
                "country": validated_data.get("country", "India"),
            },
            subtotal=subtotal,
            shipping_cost=shipping_cost,
            total=total,
            payment_method=payment_method,
            payment_status=Order.PaymentStatus.PENDING if is_cod else Order.PaymentStatus.PAID,
            status=Order.Status.CONFIRMED,
            payment_intent_id=payment_intent_id or ("" if is_cod else f"pi_sim_{uuid.uuid4().hex[:12]}"),
        )

        for item in items:
            OrderItem.objects.create(
                order=order,
                product=item.product,
                product_title=item.product.title,
                size=item.size,
                color=item.color,
                quantity=item.quantity,
                price=item.product.price,
            )
            item.product.stock = max(0, item.product.stock - item.quantity)
            item.product.save(update_fields=["stock", "updated_at"])

        cart.items.all().delete()

    return order, None


class OrderListCreateAPIView(APIView):
    """GET /api/orders/ (authenticated user's orders) and POST /api/orders/ (create order from cart)."""

    def get_permissions(self):
        if self.request.method == "GET":
            return [IsAuthenticated()]
        return [AllowAny()]

    def get(self, request):
        orders = Order.objects.filter(user=request.user).prefetch_related("items")
        return Response(OrderSerializer(orders, many=True).data)

    def post(self, request):
        serializer = OrderCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        order, error = _create_order_from_cart(request, serializer.validated_data)
        if error:
            return Response({"detail": error}, status=status.HTTP_400_BAD_REQUEST)
        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)


class CreatePaymentIntentAPIView(APIView):
    """Create a Stripe PaymentIntent (or simulated intent in local dev mode)."""

    permission_classes = [AllowAny]

    def post(self, request):
        cart = get_or_create_cart(request, create=False)
        if not cart or not cart.items.exists():
            return Response({"detail": "Cart is empty."}, status=status.HTTP_400_BAD_REQUEST)

        amount_paise = int(cart.grand_total * 100)
        secret_key = settings.STRIPE_SECRET_KEY
        if secret_key and not secret_key.endswith("placeholder"):
            stripe.api_key = secret_key
            intent = stripe.PaymentIntent.create(
                amount=amount_paise,
                currency="inr",
                automatic_payment_methods={"enabled": True},
            )
            return Response({"client_secret": intent.client_secret, "payment_intent_id": intent.id})

        sim_id = f"pi_sim_{uuid.uuid4().hex[:14]}"
        return Response(
            {
                "client_secret": f"{sim_id}_secret_demo",
                "payment_intent_id": sim_id,
                "mode": "demo",
            }
        )


class StripeWebhookAPIView(APIView):
    """Handle Stripe webhook events to update Order payment status."""

    permission_classes = [AllowAny]

    def post(self, request):
        payload = request.body
        sig_header = request.META.get("HTTP_STRIPE_SIGNATURE", "")
        webhook_secret = settings.STRIPE_WEBHOOK_SECRET

        if not webhook_secret or webhook_secret.endswith("placeholder"):
            return Response({"status": "ignored_demo_mode"})

        try:
            event = stripe.Webhook.construct_event(payload, sig_header, webhook_secret)
        except (ValueError, stripe.error.SignatureVerificationError):
            return Response({"detail": "Invalid webhook signature."}, status=status.HTTP_400_BAD_REQUEST)

        if event["type"] == "payment_intent.succeeded":
            pi = event["data"]["object"]
            Order.objects.filter(payment_intent_id=pi["id"]).update(
                payment_status=Order.PaymentStatus.PAID,
                status=Order.Status.CONFIRMED,
            )
        elif event["type"] == "payment_intent.payment_failed":
            pi = event["data"]["object"]
            Order.objects.filter(payment_intent_id=pi["id"]).update(
                payment_status=Order.PaymentStatus.FAILED
            )

        return Response({"status": "received"})
