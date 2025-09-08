from django.core.management.base import BaseCommand
import csv
from shipping.models import Province,City

class Command(BaseCommand):
    help = 'وارد کردن استان‌ها و شهرها از فایل CSV'

    def handle(self, *args, **options):

        # --- بارگذاری شهرها ---
        with open('cities.csv', encoding='utf-8') as f:
            reader = csv.reader(f)
            for row in reader:
                city_name = row[0].strip()
                province_index = int(row[1])
                # City.objects.create(name=city_name, province=province)
                print(city_name, province_index)