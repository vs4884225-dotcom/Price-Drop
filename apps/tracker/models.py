from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models


class PriceHistory(models.Model):
    product = models.ForeignKey("products.Product", on_delete=models.CASCADE, related_name="history")
    price = models.DecimalField("Lowest price (₹)", max_digits=10, decimal_places=2)
    seller = models.ForeignKey("products.Seller", on_delete=models.SET_NULL, null=True, blank=True)
    recorded_at = models.DateTimeField()

    class Meta:
        ordering = ["recorded_at"]
        verbose_name_plural = "price history"

    def __str__(self):
        return f"{self.product} ₹{self.price} on {self.recorded_at:%d %b %Y}"


class PriceAlert(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="alerts")
    product = models.ForeignKey("products.Product", on_delete=models.CASCADE, related_name="alerts")
    target_price = models.DecimalField("Target price (₹)", max_digits=10, decimal_places=2,
                                       validators=[MinValueValidator(Decimal("1"))])
    email_me = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    triggered_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "product")
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user} wants {self.product} ≤ ₹{self.target_price}"
