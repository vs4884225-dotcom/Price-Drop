"""Populate PriceDrop with realistic demo data (categories, sellers, products, price history)."""
import random
from datetime import timedelta
from decimal import Decimal

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from apps.notifications.models import Notification
from apps.products.image_factory import build_product_image
from apps.products.models import Category, Product, Seller, SellerPrice
from apps.tracker.models import PriceAlert, PriceHistory

CATEGORIES = [
    ("Mobiles", "fa-mobile-screen-button"),
    ("Laptops", "fa-laptop"),
    ("Audio", "fa-headphones"),
    ("Wearables", "fa-clock"),
    ("Home Appliances", "fa-blender"),
]

SELLERS = [
    ("ShopKart", "https://www.example-shopkart.in", "#1d4ed8", Decimal("4.3")),
    ("MegaMart", "https://www.example-megamart.in", "#0f766e", Decimal("4.1")),
    ("DealBazaar", "https://www.example-dealbazaar.in", "#b45309", Decimal("3.9")),
]

# (name, category, brand, MRP, rating, description)
PRODUCTS = [
    ("Samsung Galaxy S24 5G", "Mobiles", "Samsung", 79999, 4.6,
     "6.2-inch Dynamic AMOLED 2X display, Exynos 2400 processor, 50MP triple camera and 4000mAh battery."),
    ("Apple iPhone 15", "Mobiles", "Apple", 79900, 4.7,
     "6.1-inch Super Retina XDR display, A16 Bionic chip, 48MP main camera and USB-C charging."),
    ("OnePlus 12R", "Mobiles", "OnePlus", 45999, 4.4,
     "Snapdragon 8 Gen 2, 120Hz ProXDR display and 100W SUPERVOOC fast charging."),
    ("Redmi Note 13 Pro", "Mobiles", "Xiaomi", 25999, 4.2,
     "200MP OIS camera, 120Hz AMOLED display and 67W turbo charging in a slim curved body."),
    ("Realme Narzo 70 Turbo", "Mobiles", "Realme", 17999, 4.0,
     "Dimensity 7300 Energy chip, 45W charging and a 120Hz display for smooth gaming."),
    ("Apple MacBook Air M3", "Laptops", "Apple", 114900, 4.8,
     "13.6-inch Liquid Retina display, Apple M3 chip, 8GB unified memory and 18-hour battery life."),
    ("Dell Inspiron 15", "Laptops", "Dell", 62990, 4.1,
     "13th Gen Intel Core i5, 16GB RAM, 512GB SSD and a 15.6-inch FHD anti-glare display."),
    ("HP Pavilion 14", "Laptops", "HP", 58999, 4.2,
     "Intel Core i5-1335U, 16GB DDR4 RAM, 512GB SSD and Backlit keyboard with fingerprint reader."),
    ("Lenovo IdeaPad Slim 3", "Laptops", "Lenovo", 48990, 4.0,
     "AMD Ryzen 5 7520U, 8GB LPDDR5 RAM and a 15.6-inch FHD display weighing just 1.6kg."),
    ("ASUS TUF Gaming A15", "Laptops", "ASUS", 84990, 4.4,
     "Ryzen 7 7435HS with RTX 4050 graphics, 144Hz display and military-grade durability."),
    ("Sony WH-1000XM5", "Audio", "Sony", 34990, 4.7,
     "Industry-leading noise cancellation, 30-hour battery and multipoint Bluetooth connection."),
    ("boAt Rockerz 550", "Audio", "boAt", 4499, 4.1,
     "50mm drivers, 20-hour playback and a padded over-ear design for long listening sessions."),
    ("JBL Flip 6 Speaker", "Audio", "JBL", 11999, 4.5,
     "IP67 waterproof portable speaker with bold JBL Original Pro Sound and 12-hour playtime."),
    ("Apple AirPods Pro (2nd gen)", "Audio", "Apple", 26900, 4.6,
     "Active Noise Cancellation, Adaptive Transparency and the MagSafe charging case with USB-C."),
    ("Noise Buds VS104", "Audio", "Noise", 2999, 3.9,
     "Quad-mic ENC, 45-hour total playtime and instant pairing for everyday use."),
    ("Apple Watch SE (2nd gen)", "Wearables", "Apple", 29900, 4.5,
     "Retina display, crash detection, sleep tracking and watchOS fitness features."),
    ("Samsung Galaxy Watch 6", "Wearables", "Samsung", 29999, 4.3,
     "Super AMOLED display, body composition analysis and advanced sleep coaching."),
    ("Noise ColorFit Pro 5", "Wearables", "Noise", 5999, 4.0,
     "1.85-inch AMOLED display, Bluetooth calling and over 100 sports modes."),
    ("Philips Air Fryer HD9252", "Home Appliances", "Philips", 12995, 4.4,
     "4.1L Rapid Air technology air fryer that cuts up to 90% of the fat from frying."),
    ("Prestige Induction Cooktop", "Home Appliances", "Prestige", 4245, 4.0,
     "1900W induction cooktop with Indian menu presets, soft-touch buttons and auto shut-off."),
]


class Command(BaseCommand):
    help = "Load demo categories, sellers, products, seller prices, price history and a demo user."

    def add_arguments(self, parser):
        parser.add_argument("--reset", action="store_true",
                            help="Delete existing catalogue data before loading.")

    @transaction.atomic
    def handle(self, *args, **options):
        random.seed(20)

        if options["reset"]:
            PriceHistory.objects.all().delete()
            SellerPrice.objects.all().delete()
            Product.objects.all().delete()
            Category.objects.all().delete()
            Seller.objects.all().delete()
            self.stdout.write(self.style.WARNING("Existing catalogue data deleted."))

        categories = {}
        for name, icon in CATEGORIES:
            category, _ = Category.objects.get_or_create(name=name, defaults={"icon": icon})
            category.icon = icon
            category.save()
            categories[name] = category

        sellers = []
        for name, website, color, rating in SELLERS:
            seller, _ = Seller.objects.get_or_create(
                name=name, defaults={"website": website, "color": color, "rating": rating})
            sellers.append(seller)

        for name, category, brand, mrp, rating, description in PRODUCTS:
            product, _ = Product.objects.get_or_create(name=name, defaults={
                "category": categories[category], "brand": brand, "mrp": Decimal(mrp),
                "rating": Decimal(str(rating)), "description": description,
            })
            product.category = categories[category]
            product.brand = brand
            product.mrp = Decimal(mrp)
            product.rating = Decimal(str(rating))
            product.description = description
            product.save()
            product.image = build_product_image(product)
            product.save(update_fields=["image"])

            # Each seller quotes a different discount off MRP, so comparison is meaningful.
            for index, seller in enumerate(sellers):
                discount = random.uniform(0.06, 0.28) + index * 0.015
                price = Decimal(int(mrp * (1 - discount) / 10) * 10)
                SellerPrice.objects.update_or_create(
                    product=product, seller=seller,
                    defaults={"price": price,
                              "url": f"{seller.website}/product/{product.slug}",
                              "in_stock": random.random() > 0.08})

            self._build_history(product)

        self._demo_user(sellers)
        self.stdout.write(self.style.SUCCESS(
            f"Seeded {Category.objects.count()} categories, {Seller.objects.count()} sellers, "
            f"{Product.objects.count()} products, {SellerPrice.objects.count()} seller prices and "
            f"{PriceHistory.objects.count()} price-history records."))

    def _build_history(self, product):
        """Replace auto-generated history with a 12-point back-dated series."""
        product.history.all().delete()
        offer = product.best_offer
        if offer is None:
            return
        current = float(offer.price)
        today = timezone.now()
        start = current * random.uniform(1.06, 1.20)
        points, price = [], start
        for week in range(11, -1, -1):
            if week == 0:
                price = current
            else:
                # Drift randomly, but glide towards today's real price as we approach it.
                drift = price * random.uniform(0.985, 1.015)
                pull = week / 11
                price = drift * pull + current * (1 - pull)
            points.append(PriceHistory(
                product=product, seller=offer.seller,
                price=Decimal(int(price / 10) * 10),
                recorded_at=today - timedelta(days=week * 7)))
        PriceHistory.objects.bulk_create(points)

    def _demo_user(self, sellers):
        from apps.tracker.services import check_alerts
        from apps.wishlist.models import Wishlist

        user, created = User.objects.get_or_create(
            username="demo", defaults={"email": "demo@pricedrop.local", "first_name": "Demo"})
        if created:
            user.set_password("demo12345")
            user.save()
            self.stdout.write(self.style.SUCCESS("Demo shopper created — username: demo / password: demo12345"))

        for product in Product.objects.all()[:5]:
            Wishlist.objects.get_or_create(user=user, product=product)

        # One alert that is already satisfied, so the demo dashboard shows a real notification.
        hot = Product.objects.first()
        if hot and hot.lowest_price:
            PriceAlert.objects.update_or_create(
                user=user, product=hot,
                defaults={"target_price": hot.lowest_price + Decimal("500"), "is_active": True})
        far = Product.objects.last()
        if far and far.lowest_price:
            PriceAlert.objects.update_or_create(
                user=user, product=far,
                defaults={"target_price": (far.lowest_price * Decimal("0.7")).quantize(Decimal("1")),
                          "is_active": True})
        check_alerts()
        if not Notification.objects.filter(user=user, kind="info").exists():
            Notification.objects.create(
                user=user, kind="info",
                message="Welcome to PriceDrop! Your wishlist is being tracked across all sellers.")
