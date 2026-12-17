from django.contrib import admin

from .models import PriceAlert, PriceHistory
from .services import check_alerts


@admin.register(PriceHistory)
class PriceHistoryAdmin(admin.ModelAdmin):
    list_display = ("product", "price", "seller", "recorded_at")
    list_filter = ("seller", "recorded_at")
    search_fields = ("product__name",)
    date_hierarchy = "recorded_at"
    list_select_related = ("product", "seller")


@admin.register(PriceAlert)
class PriceAlertAdmin(admin.ModelAdmin):
    list_display = ("user", "product", "target_price", "is_active", "email_me", "triggered_at", "created_at")
    list_filter = ("is_active", "email_me")
    search_fields = ("user__username", "product__name")
    list_select_related = ("user", "product")
    actions = ["run_price_check"]

    @admin.action(description="Run the price-drop check now")
    def run_price_check(self, request, queryset):
        self.message_user(request, f"{check_alerts()} alert(s) triggered.")
