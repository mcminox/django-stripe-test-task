from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from payments.models import Item


class Command(BaseCommand):
    def handle(self, *args, **options):
        Item.objects.get_or_create(
            name="Item USD",
            defaults={"description": "Demo USD item", "price": "10.00", "currency": "usd"},
        )
        Item.objects.get_or_create(
            name="Item EUR",
            defaults={"description": "Demo EUR item", "price": "12.00", "currency": "eur"},
        )
        User = get_user_model()
        if not User.objects.filter(username="admin").exists():
            User.objects.create_superuser("admin", "admin@example.com", "admin12345")
