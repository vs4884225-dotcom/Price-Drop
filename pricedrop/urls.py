from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

admin.site.site_header = "PriceDrop Admin"
admin.site.site_title = "PriceDrop Admin"
admin.site.index_title = "Manage PriceDrop"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("apps.accounts.urls")),
    path("wishlist/", include("apps.wishlist.urls")),
    path("tracker/", include("apps.tracker.urls")),
    path("cart/", include("apps.cart.urls")),
    path("notifications/", include("apps.notifications.urls")),
    path("", include("apps.products.urls")),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
