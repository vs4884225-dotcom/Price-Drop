from django.core.management.base import BaseCommand

from apps.tracker.services import check_alerts


class Command(BaseCommand):
    help = "Compare every active price alert with the current lowest price and notify users."

    def handle(self, *args, **options):
        fired = check_alerts()
        if fired:
            self.stdout.write(self.style.SUCCESS(f"Price check complete: {fired} alert(s) triggered."))
        else:
            self.stdout.write("Price check complete: no target prices reached.")
