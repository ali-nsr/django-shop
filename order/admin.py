from django.contrib import admin
from . import models


class ItemOrderInline(admin.StackedInline):
    model = models.ItemOrder
    extra = 0


class OrderAdmin(admin.ModelAdmin):
    model = models.Order
    list_display = (
        'user', 'first_name', 'last_name', 'province', 'city', 'phone', 'total', 'order_code', 'status', 'is_paid',
        'created_date', 'expire_date',)
    list_filter = ('created_date',)
    list_editable = ('status',)
    inlines = [ItemOrderInline]


class ItemOrder(admin.ModelAdmin):
    list_display = ('user', 'quantity',)


admin.site.register(models.Order, OrderAdmin)
admin.site.register(models.ItemOrder, ItemOrder)
