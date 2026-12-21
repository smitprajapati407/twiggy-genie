import json

from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import transaction
from restaurants.models import Restaurant, Dish

class Command(BaseCommand):
    help = 'Load restaurant and dishes from JSON'
    @transaction.atomic
    def handle(self, *args, **options):
        self.load('restaurants.json', Restaurant)
        self.load('dishes.json', Dish)

    def load(self, filename, model):
        path = settings.BASE_DIR / "data" / filename   
        with open(path, encoding='utf-8') as f:
            rows = json.load(f)

        for row in rows:
            model.objects.update_or_create(id=row['id'], defaults=row)
        self.stdout.write(f"Loaded {len(rows)} rows from {filename}")

   