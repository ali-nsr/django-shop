import django_filters
from django import forms

from .models import Product, Brand, Category


class ProductFilter(django_filters.FilterSet):
    CHOICE_PRICE = (
        ('expensive_sort', 'گران ترین'),
        ('cheap_sort', 'ارزان ترین'),
    )
    CHOICE_DATE = (
        ('old_sort', 'قدیمی ترین'),
        ('new_sort', 'جدید ترین'),
    )
    DISCOUNT_CHOICE = (
        ('most_discount_sort', 'پر تخفیف ترین'),
    )
    SELL_CHOICE = (
        ('sell', 'پر فروش ترین'),
    )

    min_price = django_filters.NumberFilter(field_name='product_variant__unit_price', lookup_expr='gte')
    max_price = django_filters.NumberFilter(field_name='product_variant__unit_price', lookup_expr='lte')
    categories = django_filters.ModelMultipleChoiceFilter(queryset=Category.objects.all(),
                                                        widget=forms.CheckboxSelectMultiple)
    brand = django_filters.ModelMultipleChoiceFilter(queryset=Brand.objects.all(), widget=forms.CheckboxSelectMultiple)
    price_filter = django_filters.ChoiceFilter(choices=CHOICE_PRICE, method='price_filter_method')
    date_filter = django_filters.ChoiceFilter(choices=CHOICE_DATE, method='date_filter_method')
    discount_filter = django_filters.ChoiceFilter(choices=DISCOUNT_CHOICE, method='discount_filter_method')
    sell_filter = django_filters.ChoiceFilter(choices=SELL_CHOICE, method='sell_filter_method')

    def price_filter_method(self, queryset, name, value):
        data = 'product_variant__unit_price' if value == 'cheap_sort' else '-product_variant__unit_price'
        return queryset.order_by(data)

    def date_filter_method(self, queryset, name, value):
        data = 'created_date' if value == 'old_sort' else '-created_date'
        return queryset.order_by(data)

    def discount_filter_method(self, queryset, name, value):
        if value == 'most_discount_sort':
            data = '-product_variant__unit_price_discount'
            return queryset.order_by(data)


    def sell_filter_method(self, queryset, name, value):
        if value == 'sells':
            data = '-sells'
            return queryset.order_by(data)
        return queryset


    class Meta:
        model = Product
        fields = []