from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from apps.products.models import Product

from .models import Cart, CartItem


def _get_cart(user):
    cart, _ = Cart.objects.get_or_create(user=user)
    return cart


@login_required
def cart_view(request):
    cart = _get_cart(request.user)
    items = cart.items.select_related("product", "product__category").prefetch_related("product__prices__seller")
    mrp_total = sum(i.product.mrp * i.quantity for i in items)
    total = sum(i.subtotal for i in items)
    return render(request, "cart/cart.html", {
        "cart": cart, "items": items, "total": total,
        "mrp_total": mrp_total, "savings": max(mrp_total - total, 0),
    })


@login_required
def add_to_cart(request, slug):
    product = get_object_or_404(Product, slug=slug)
    if product.lowest_price is None:
        messages.error(request, "This product has no seller price yet.")
        return redirect(product.get_absolute_url())
    item, created = CartItem.objects.get_or_create(cart=_get_cart(request.user), product=product)
    if not created:
        if item.quantity >= 10:
            messages.info(request, "Maximum quantity (10) reached for this product.")
        else:
            item.quantity += 1
            item.save(update_fields=["quantity"])
            messages.success(request, f"Quantity updated — “{product.name}” ×{item.quantity}.")
    else:
        messages.success(request, f"“{product.name}” added to your cart.")
    return redirect(request.POST.get("next") or request.GET.get("next") or "cart:view")


@login_required
def update_cart(request, pk):
    item = get_object_or_404(CartItem, pk=pk, cart__user=request.user)
    action = request.POST.get("action", "")
    quantity_raw = request.POST.get("quantity", "")

    if action == "inc":
        quantity = item.quantity + 1
    elif action == "dec":
        quantity = item.quantity - 1
    elif quantity_raw.isdigit():
        quantity = int(quantity_raw)
    else:
        messages.error(request, "Please enter a valid quantity.")
        return redirect("cart:view")

    if quantity < 1:
        item.delete()
        messages.success(request, f"“{item.product.name}” removed from your cart.")
    elif quantity > 10:
        messages.error(request, "You can order at most 10 units of a product.")
    else:
        item.quantity = quantity
        item.save(update_fields=["quantity"])
        messages.success(request, "Cart updated.")
    return redirect("cart:view")


@login_required
def remove_from_cart(request, pk):
    item = get_object_or_404(CartItem, pk=pk, cart__user=request.user)
    name = item.product.name
    item.delete()
    messages.success(request, f"“{name}” removed from your cart.")
    return redirect("cart:view")


@login_required
def clear_cart(request):
    _get_cart(request.user).items.all().delete()
    messages.success(request, "Your cart is now empty.")
    return redirect("cart:view")
