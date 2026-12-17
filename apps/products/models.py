from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models
from django.urls import reverse
from django.utils.text import slugify


class Category(models.Model):
    name = models.CharField(max_length=80, unique=True)
    slug = models.SlugField(unique=True, blank=True)
    icon = models.CharField(max_length=40, default="fa-tag", help_text="Font Awesome class, e.g. fa-mobile-screen")

    class Meta:
        verbose_name_plural = "categories"
        ordering = ["name"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Seller(models.Model):
    name = models.CharField(max_length=80, unique=True)
    website = models.URLField(blank=True)
    color = models.CharField(max_length=7, default="#1d4ed8")
    rating = models.DecimalField(max_digits=2, decimal_places=1, default=4.0)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Product(models.Model):
    name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True, max_length=220)
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="products")
    brand = models.CharField(max_length=80, blank=True)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to="products/", blank=True)
    mrp = models.DecimalField("MRP (₹)", max_digits=10, decimal_places=2,
                              validators=[MinValueValidator(Decimal("1"))])
    rating = models.DecimalField(max_digits=2, decimal_places=1, default=4.0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "name"]

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.name)[:200]
            slug, n = base, 1
            while Product.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                n += 1
                slug = f"{base}-{n}"
            self.slug = slug
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("products:detail", args=[self.slug])

    @property
    def best_offer(self):
        return self.prices.select_related("seller").filter(in_stock=True).order_by("price").first() \
            or self.prices.select_related("seller").order_by("price").first()

    @property
    def lowest_price(self):
        o = self.best_offer
        return o.price if o else None

    @property
    def discount_percent(self):
        lp = self.lowest_price
        if lp and self.mrp:
            return max(0, int((1 - lp / self.mrp) * 100))
        return 0

    @property
    def image_url(self):
        return self.image.url if self.image else "/static/img/placeholder.svg"

    def __str__(self):
        return self.name


class SellerPrice(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="prices")
    seller = models.ForeignKey(Seller, on_delete=models.CASCADE, related_name="prices")
    price = models.DecimalField("Price (₹)", max_digits=10, decimal_places=2,
                                validators=[MinValueValidator(Decimal("1"))])
    url = models.URLField("Purchase link", blank=True)
    in_stock = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("product", "seller")
        ordering = ["price"]

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Local import avoids circular imports between apps.
        from apps.tracker.services import record_price_and_check_alerts
        record_price_and_check_alerts(self.product)

    def delete(self, *args, **kwargs):
        product = self.product
        super().delete(*args, **kwargs)
        from apps.tracker.services import record_price_and_check_alerts
        record_price_and_check_alerts(product)

    def __str__(self):
        return f"{self.product} @ {self.seller}: ₹{self.price}"
