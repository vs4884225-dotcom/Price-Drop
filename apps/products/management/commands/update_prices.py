"""Simulate a daily price refresh from sellers, then run the alert check."""
import random
from decimal import Decimal

from django.core.management.base import BaseCommand

from apps.products.models import SellerPrice
from apps.tracker.services import check_alerts


class Command(BaseCommand):
    help = "Nudge every seller price by a few percent (demo of a scheduled price refresh)."

    def add_arguments(self, parser):
        parser.add_argument("--drop", action="store_true",
                           help="Only lower prices, so pending alerts are likely to trigger.")

    def handle(self, *args, **options):
        changed = 0
        for offer in SellerPrice.objects.select_related("product"):
            factor = random.uniform(0.88, 0.99) if options["drop"] else random.uniform(0.95, 1.05)
            new_price = Decimal(max(int(float(offer.price) * factor / 10) * 10, 100))
            if new_price != offer.price:
                offer.price = new_price
                offer.save()  # save() records price history and checks alerts
                changed += 1
        fired = check_alerts()
        self.stdout.write(self.style.SUCCESS(
            f"{changed} seller price(s) updated, {fired} alert(s) triggered."))
