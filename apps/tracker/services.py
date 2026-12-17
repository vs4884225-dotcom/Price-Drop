from django.core.mail import send_mail
from django.utils import timezone

from .models import PriceAlert, PriceHistory


def record_price_and_check_alerts(product):
    """Store today's lowest price in PriceHistory (if it changed) and check alerts."""
    offer = product.best_offer
    if offer is None:
        return
    last = product.history.order_by("-recorded_at").first()
    if last is None or last.price != offer.price:
        PriceHistory.objects.create(product=product, price=offer.price, seller=offer.seller,
                                    recorded_at=timezone.now())
    check_alerts(product)


def check_alerts(product=None):
    """Compare lowest prices with active alert targets; notify users. Returns count triggered."""
    from apps.notifications.models import Notification

    qs = PriceAlert.objects.filter(is_active=True).select_related("user", "product")
    if product is not None:
        qs = qs.filter(product=product)
    fired = 0
    for alert in qs:
        low = alert.product.lowest_price
        if low is not None and low <= alert.target_price:
            offer = alert.product.best_offer
            msg = (f"Price drop! {alert.product.name} is now ₹{low:,.0f} at {offer.seller.name} "
                   f"(your target: ₹{alert.target_price:,.0f}).")
            Notification.objects.create(user=alert.user, product=alert.product, kind="drop", message=msg)
            alert.is_active = False
            alert.triggered_at = timezone.now()
            alert.save(update_fields=["is_active", "triggered_at"])
            if alert.email_me and alert.user.email:
                send_mail("PriceDrop alert: " + alert.product.name, msg, None, [alert.user.email],
                          fail_silently=True)
            fired += 1
    return fired
