"""Counters and wishlist state shown in the navigation bar on every page."""
from django.db.models import Sum


def counters(request):
    ctx = {"cart_count": 0, "wishlist_count": 0, "unread_count": 0, "wishlist_ids": set()}
    user = request.user
    if user.is_authenticated:
        from apps.cart.models import CartItem

        ctx["cart_count"] = CartItem.objects.filter(cart__user=user).aggregate(
            total=Sum("quantity"))["total"] or 0
        ctx["wishlist_ids"] = set(user.wishlist_items.values_list("product_id", flat=True))
        ctx["wishlist_count"] = len(ctx["wishlist_ids"])
        ctx["unread_count"] = user.notifications.filter(is_read=False).count()
    return ctx
