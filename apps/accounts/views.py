from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.db.models import Min
from django.shortcuts import redirect, render

from apps.cart.models import CartItem
from apps.notifications.models import Notification
from apps.tracker.models import PriceAlert
from apps.wishlist.models import Wishlist

from .forms import LoginForm, ProfileForm, RegisterForm


class PriceDropLoginView(LoginView):
    template_name = "accounts/login.html"
    authentication_form = LoginForm
    redirect_authenticated_user = True

    def form_valid(self, form):
        messages.success(self.request, f"Welcome back, {form.get_user().first_name or form.get_user().username}!")
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(self.request, "Invalid username or password. Please try again.")
        return super().form_invalid(form)


def register_view(request):
    if request.user.is_authenticated:
        return redirect("products:home")
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        Notification.objects.create(
            user=user, kind="info",
            message="Welcome to PriceDrop! Add products to your wishlist and set a target price to get alerts.")
        messages.success(request, "Your account is ready. Happy saving!")
        return redirect("products:home")
    if request.method == "POST":
        messages.error(request, "Please fix the errors below.")
    return render(request, "accounts/register.html", {"form": form})


def logout_view(request):
    if request.user.is_authenticated:
        logout(request)
        messages.success(request, "You have been logged out.")
    return redirect("products:home")


@login_required
def profile_view(request):
    profile = request.user.profile
    form = ProfileForm(request.POST or None, instance=profile)
    if request.method == "POST":
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully.")
            return redirect("accounts:profile")
        messages.error(request, "Please fix the errors below.")
    return render(request, "accounts/profile.html", {"form": form, "profile": profile})


@login_required
def dashboard_view(request):
    user = request.user
    wishlist = (Wishlist.objects.filter(user=user)
                .select_related("product", "product__category")
                .prefetch_related("product__prices__seller"))
    alerts = PriceAlert.objects.filter(user=user).select_related("product").prefetch_related("product__prices")
    notifications = Notification.objects.filter(user=user).select_related("product")[:6]
    cart_items = CartItem.objects.filter(cart__user=user).select_related("product")

    cart_total = sum(item.subtotal for item in cart_items)
    tracked_value = sum(item.product.lowest_price or 0 for item in wishlist)
    mrp_value = sum(item.product.mrp for item in wishlist)

    stats = {
        "wishlist": wishlist.count(),
        "alerts_active": alerts.filter(is_active=True).count(),
        "alerts_hit": alerts.filter(is_active=False).count(),
        "cart_items": sum(i.quantity for i in cart_items),
        "cart_total": cart_total,
        "savings": max(mrp_value - tracked_value, 0),
        "unread": Notification.objects.filter(user=user, is_read=False).count(),
    }

    # Data for the dashboard chart: lowest price per wishlisted product.
    chart = (Wishlist.objects.filter(user=user)
             .annotate(low=Min("product__prices__price"))
             .values_list("product__name", "low")[:8])
    chart_labels = [name[:18] for name, low in chart if low is not None]
    chart_values = [float(low) for name, low in chart if low is not None]

    return render(request, "dashboard/dashboard.html", {
        "stats": stats, "wishlist": wishlist[:4], "alerts": alerts[:5],
        "notifications": notifications, "chart_labels": chart_labels, "chart_values": chart_values,
    })
