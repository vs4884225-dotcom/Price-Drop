from django.contrib import admin
from django.utils.html import format_html

from .models import Category, Product, Seller, SellerPrice


class SellerPriceInline(admin.TabularInline):
    model = SellerPrice
    extra = 1
    fields = ("seller", "price", "url", "in_stock")


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "icon", "product_count")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name",)

    @admin.display(description="Products")
    def product_count(self, obj):
        return obj.products.count()


@admin.register(Seller)
class SellerAdmin(admin.ModelAdmin):
    list_display = ("name", "website", "rating", "swatch", "offer_count")
    search_fields = ("name",)

    @admin.display(description="Colour")
    def swatch(self, obj):
        return format_html('<span style="display:inline-block;width:16px;height:16px;border-radius:4px;'
                           'background:{}"></span>', obj.color)

    @admin.display(description="Offers")
    def offer_count(self, obj):
        return obj.prices.count()


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "brand", "mrp", "best_price", "discount_percent", "rating")
    list_filter = ("category", "brand")
    search_fields = ("name", "brand", "description")
    prepopulated_fields = {"slug": ("name",)}
    inlines = [SellerPriceInline]
    list_select_related = ("category",)

    @admin.display(description="Lowest price")
    def best_price(self, obj):
        price = obj.lowest_price
        return f"₹{price:,.0f}" if price else "—"

    @admin.display(description="Discount")
    def discount_percent(self, obj):
        return f"{obj.discount_percent}%"


@admin.register(SellerPrice)
class SellerPriceAdmin(admin.ModelAdmin):
    list_display = ("product", "seller", "price", "in_stock", "updated_at")
    list_filter = ("seller", "in_stock")
    list_editable = ("price", "in_stock")
    search_fields = ("product__name", "seller__name")
    list_select_related = ("product", "seller")
