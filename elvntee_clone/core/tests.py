"""End-to-end tests for ELVN.TEE storefront, APIs, cart merge, and checkout."""
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient

from cart.models import Cart, CartItem
from orders.models import Order
from products.models import Collection, Product

User = get_user_model()


class StorefrontAndAPITests(TestCase):
    def setUp(self):
        self.client_api = APIClient()
        self.collection = Collection.objects.create(
            name="Drop 04", slug="drop-04", description="Heavyweight drop"
        )
        self.product = Product.objects.create(
            title="Cobalt Puff Tee",
            slug="cobalt-puff-tee",
            description="240 GSM oversized tee",
            price="1799.00",
            original_price="2299.00",
            category="tees",
            sizes=["S", "M", "L", "XL"],
            colors=[{"name": "Off-White", "hex": "#FAF9F6"}],
            stock=10,
            is_new_arrival=True,
            is_best_seller=True,
        )
        self.product.collections.add(self.collection)

    def test_pages_render_successfully(self):
        for url in [
            reverse("core:home"),
            reverse("products:shop_all"),
            reverse("products:collection_detail", kwargs={"slug": self.collection.slug}),
            reverse("products:product_detail", kwargs={"slug": self.product.slug}),
            reverse("cart:cart_page"),
            reverse("core:health_check"),
        ]:
            resp = self.client.get(url)
            self.assertEqual(resp.status_code, 200, f"Failed on {url}")

    def test_product_api_list_and_detail(self):
        resp = self.client_api.get("/api/products/")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.data["count"], 1)

        detail = self.client_api.get(f"/api/products/{self.product.slug}/")
        self.assertEqual(detail.status_code, 200)
        self.assertEqual(detail.data["discount_percentage"], 22)

    def test_cart_crud_and_checkout_flow(self):
        # Add item to cart
        add_resp = self.client_api.post(
            "/api/cart/items/",
            {"product_id": self.product.id, "quantity": 2, "size": "L", "color": "Off-White"},
            format="json",
        )
        self.assertEqual(add_resp.status_code, 201)
        self.assertEqual(add_resp.data["total_items"], 2)
        item_id = add_resp.data["items"][0]["id"]

        # Update quantity
        patch_resp = self.client_api.patch(
            f"/api/cart/items/{item_id}/", {"quantity": 3}, format="json"
        )
        self.assertEqual(patch_resp.status_code, 200)
        self.assertEqual(patch_resp.data["total_items"], 3)

        # Create payment intent (demo mode)
        pi_resp = self.client_api.post("/api/orders/payment-intent/", {}, format="json")
        self.assertEqual(pi_resp.status_code, 200)
        pi_id = pi_resp.data["payment_intent_id"]

        # Place order
        order_resp = self.client_api.post(
            "/api/orders/",
            {
                "email": "buyer@elvntee.in",
                "full_name": "Aarav Mehta",
                "phone": "9876543210",
                "address_line1": "12 Bandra West",
                "city": "Mumbai",
                "state": "MH",
                "postal_code": "400050",
                "payment_method": "stripe",
                "payment_intent_id": pi_id,
            },
            format="json",
        )
        self.assertEqual(order_resp.status_code, 201)
        order_number = order_resp.data["order_number"]

        # Verify stock decremented & cart cleared
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 7)
        self.assertTrue(Order.objects.filter(order_number=order_number).exists())

        cart_resp = self.client_api.get("/api/cart/")
        self.assertEqual(cart_resp.data["total_items"], 0)

        # Confirmation page renders
        conf_resp = self.client.get(reverse("orders:confirmation", kwargs={"order_number": order_number}))
        self.assertEqual(conf_resp.status_code, 200)

    def test_session_cart_merges_on_login(self):
        user = User.objects.create_user("streetuser", "street@elvntee.in", "pass12345")
        # Add to anonymous session cart
        self.client.post(
            "/api/cart/items/",
            {"product_id": self.product.id, "quantity": 1, "size": "M", "color": "Off-White"},
            content_type="application/json",
        )
        # Login via web form
        login_resp = self.client.post(
            reverse("accounts:login"),
            {"username": "streetuser", "password": "pass12345"},
        )
        self.assertEqual(login_resp.status_code, 302)
        user_cart = Cart.objects.get(user=user)
        self.assertEqual(user_cart.total_items, 1)
