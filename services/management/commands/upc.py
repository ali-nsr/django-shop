import csv
from django.core.management.base import BaseCommand
from shipping.models import Province, City  # اسم app خودت رو اینجا بذار

class Command(BaseCommand):
    help = 'وارد کردن استان‌ها و شهرها از فایل CSV با نام فارسی استان'

    def handle(self, *args, **options):
        provinces = {}

        # --- وارد کردن استان‌ها ---
        with open('provinces.csv', encoding='utf-8') as pf:
            reader = csv.reader(pf)
            for row in reader:
                name = row[0].strip()
                if name:
                    province, _ = Province.objects.get_or_create(name=name)
                    provinces[name] = province
                    self.stdout.write(f'✅ استان: {name}')

        # --- وارد کردن شهرها ---
        with open('cities.csv', encoding='utf-8') as cf:
            reader = csv.reader(cf)
            for row in reader:
                city_name = row[0].strip()
                province_name = row[1].strip()
                province = provinces.get(province_name)
                if province:
                    _, created = City.objects.get_or_create(name=city_name, province=province)
                    if created:
                        self.stdout.write(f'🏙️ شهر: {city_name} ← {province.name}')
                else:
                    self.stderr.write(f'⚠️ استان "{province_name}" پیدا نشد برای شهر "{city_name}"')
