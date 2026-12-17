from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from apps.products.models import Product
from apps.tracker.models import PriceAlert

from .models import Wishlist


@login_required
def wishlist_view(request):
    items = (Wishlist.objects.filter(user=request.user)
             .select_related("product", "product__category")
             .prefetch_related("product__prices__seller"))
    alerts = {a.product_id: a for a in PriceAlert.objects.filter(user=request.user)}
    rows = [{"item": i, "alert": alerts.get(i.product_id)} for i in items]
    total_mrp = sum(i.product.mrp for i in items)
    total_best = sum(i.product.lowest_price or 0 for i in items)
    return render(request, "wishlist/list.html", {
        "rows": rows, "total_mrp": total_mrp, "total_best": total_best,
        "savings": max(total_mrp - total_best, 0),
    })


@login_required
def add_to_wishlist(request, slug):
    product = get_object_or_404(Product, slug=slug)
    _, created = Wishlist.objects.get_or_create(user=request.user, product=product)
    if created:
        messages.success(request, f"“{product.name}” added to your wishlist.")
    else:
        messages.info(request, f"“{product.name}” is already in your wishlist.")
    return redirect(request.POST.get("next") or request.GET.get("next") or "wishlist:list")


@login_required
def remove_from_wishlist(request, slug):
    product = get_object_or_404(Product, slug=slug)
    deleted, _ = Wishlist.objects.filter(user=request.user, product=product).delete()
    if deleted:
        messages.success(request, f"“{product.name}” removed from your wishlist.")
    return redirect(request.POST.get("next") or request.GET.get("next") or "wishlist:list")


@login_required
def toggle_wishlist(request, slug):
    product = get_object_or_404(Product, slug=slug)
    item = Wishlist.objects.filter(user=request.user, product=product).first()
    if item:
        item.delete()
        messages.success(request, f"“{product.name}” removed from your wishlist.")
    else:
        Wishlist.objects.create(user=request.user, product=product)
        messages.success(request, f"“{product.name}” added to your wishlist.")
    return redirect(request.POST.get("next") or request.GET.get("next") or product.get_absolute_url())
