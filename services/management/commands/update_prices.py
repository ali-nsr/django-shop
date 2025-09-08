from django.core.management.base import BaseCommand
from shop.models import Variant
from django.db import transaction

class Command(BaseCommand):
    def handle(self, *args, **options):
        with transaction.atomic():
            for v in Variant.objects.all():
                if v.aed_unit_price:
                    v.save()
                    print(f'{v.product.title} UPDATED')
