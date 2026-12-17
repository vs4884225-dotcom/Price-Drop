from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from apps.tracker.services import check_alerts

from .models import Notification


@login_required
def notification_list(request):
    notifications = Notification.objects.filter(user=request.user).select_related("product")
    return render(request, "notifications/list.html", {
        "notifications": notifications,
        "unread": notifications.filter(is_read=False).count(),
    })


@login_required
def mark_read(request, pk):
    note = get_object_or_404(Notification, pk=pk, user=request.user)
    note.is_read = True
    note.save(update_fields=["is_read"])
    return redirect("notifications:list")


@login_required
def mark_all_read(request):
    updated = Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
    messages.success(request, f"{updated} notification(s) marked as read.")
    return redirect("notifications:list")


@login_required
def delete_notification(request, pk):
    get_object_or_404(Notification, pk=pk, user=request.user).delete()
    messages.success(request, "Notification deleted.")
    return redirect("notifications:list")


@login_required
def run_check(request):
    """Manually run the price-drop check (the same logic the scheduled command uses)."""
    fired = check_alerts()
    if fired:
        messages.success(request, f"Price check finished — {fired} alert(s) triggered.")
    else:
        messages.info(request, "Price check finished — no target prices reached yet.")
    return redirect("notifications:list")
