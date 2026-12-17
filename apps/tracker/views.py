from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Max, Min
from django.shortcuts import get_object_or_404, redirect, render

from apps.products.models import Product

from .forms import PriceAlertForm
from .models import PriceAlert
from .services import check_alerts


def price_history(request, slug):
    """Interactive price-history chart with trend statistics for one product."""
    product = get_object_or_404(Product.objects.select_related("category"), slug=slug)
    history = product.history.select_related("seller").order_by("recorded_at")
    stats = history.aggregate(low=Min("price"), high=Max("price"), avg=Avg("price"))

    values = [float(h.price) for h in history]
    current = product.lowest_price
    trend, change = "steady", 0
    if len(values) >= 2:
        change = values[-1] - values[-2]
        trend = "down" if change < 0 else "up" if change > 0 else "steady"

    alert = None
    if request.user.is_authenticated:
        alert = PriceAlert.objects.filter(user=request.user, product=product).first()

    return render(request, "tracker/history.html", {
        "product": product, "history": history.order_by("-recorded_at"), "stats": stats,
        "chart_labels": [h.recorded_at.strftime("%d %b") for h in history],
        "chart_values": values, "current": current, "trend": trend, "change": abs(change),
        "alert": alert,
        "below_avg": bool(stats["avg"] and current and current < stats["avg"]),
    })


@login_required
def set_alert(request, slug):
    product = get_object_or_404(Product, slug=slug)
    existing = PriceAlert.objects.filter(user=request.user, product=product).first()
    form = PriceAlertForm(request.POST or None, instance=existing, product=product)

    if request.method == "POST":
        if form.is_valid():
            alert = form.save(commit=False)
            alert.user = request.user
            alert.product = product
            alert.is_active = True
            alert.triggered_at = None
            alert.save()
            messages.success(request, f"Alert set — we will notify you when “{product.name}” "
                                      f"drops to ₹{alert.target_price:,.0f} or below.")
            check_alerts(product)
        else:
            messages.error(request, form.errors.as_text().replace("*", " ").strip())
    return redirect(request.POST.get("next") or product.get_absolute_url())


@login_required
def remove_alert(request, slug):
    product = get_object_or_404(Product, slug=slug)
    deleted, _ = PriceAlert.objects.filter(user=request.user, product=product).delete()
    if deleted:
        messages.success(request, f"Alert removed for “{product.name}”.")
    return redirect(request.POST.get("next") or product.get_absolute_url())


@login_required
def my_alerts(request):
    alerts = (PriceAlert.objects.filter(user=request.user)
              .select_related("product").prefetch_related("product__prices__seller"))
    return render(request, "tracker/alerts.html", {"alerts": alerts})
