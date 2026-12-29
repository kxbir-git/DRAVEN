"""Authentication and profile views."""
from django.contrib import messages
from django.contrib.auth import authenticate, get_user_model, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from cart.utils import merge_session_cart_to_user
from orders.models import Order

User = get_user_model()


def login_view(request):
    if request.user.is_authenticated:
        return redirect("core:home")

    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        user = authenticate(request, username=username, password=password)
        if user is None and "@" in username:
            matched = User.objects.filter(email__iexact=username).first()
            if matched:
                user = authenticate(request, username=matched.username, password=password)

        if user is not None:
            merge_session_cart_to_user(request, user)
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}.")
            next_url = request.GET.get("next") or "core:home"
            return redirect(next_url)

        messages.error(request, "Invalid credentials. Please try again.")

    return render(request, "accounts/login.html")


def register_view(request):
    if request.user.is_authenticated:
        return redirect("core:home")

    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "")
        confirm = request.POST.get("confirm_password", "")

        if not username or not email or not password:
            messages.error(request, "All fields are required.")
        elif password != confirm:
            messages.error(request, "Passwords do not match.")
        elif User.objects.filter(username__iexact=username).exists():
            messages.error(request, "That username is already taken.")
        elif User.objects.filter(email__iexact=email).exists():
            messages.error(request, "An account with this email already exists.")
        else:
            user = User.objects.create_user(username=username, email=email, password=password)
            merge_session_cart_to_user(request, user)
            login(request, user)
            messages.success(request, "Account created. Welcome to ELVN.TEE.")
            return redirect("core:home")

    return render(request, "accounts/register.html")


def logout_view(request):
    logout(request)
    messages.info(request, "You have been signed out.")
    return redirect("core:home")


@login_required
def profile_view(request):
    orders = Order.objects.filter(user=request.user).prefetch_related("items")[:10]
    return render(request, "accounts/profile.html", {"orders": orders})
