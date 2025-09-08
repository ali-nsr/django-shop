from django.core.management.base import BaseCommand
import csv
from shipping.models import Province


class Command(BaseCommand):
    help = 'Imports provinces and cities from CSV files'

    def handle(self, *args, **kwargs):
        with open('provinces.csv', encoding='utf-8') as f:
            reader = csv.reader(f)
            provinces = []
            for row in reader:
                name = row[0].strip()
                province = Province.objects.create(name=name)
                provinces.append(province)