from django.conf import settings
from django.db import models


class Notification(models.Model):
    KINDS = [("drop", "Price drop"), ("info", "Info")]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications")
    product = models.ForeignKey("products.Product", on_delete=models.CASCADE, null=True, blank=True)
    kind = models.CharField(max_length=10, choices=KINDS, default="info")
    message = models.CharField(max_length=300)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user}: {self.message[:40]}"
