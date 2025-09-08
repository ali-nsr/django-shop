from django.contrib import admin
from .models import *


class CityInline(admin.TabularInline):
    model = City


class ProvinceAdmin(admin.ModelAdmin):
    list_display = ('name',)
    inlines = [CityInline]


admin.site.register(Province, ProvinceAdmin)
admin.site.register(WeightPrice)
