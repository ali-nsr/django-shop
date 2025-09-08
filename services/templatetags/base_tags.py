from django import template
from jalali_date import datetime2jalali, date2jalali

register = template.Library()


@register.filter(name='number_to_range')
def number_to_range(number):
    return range(number)


@register.filter(name='multiple_two_int')
def multiple_two_int(value, div):
    return int((value * div))


@register.filter(name='sub_two_int')
def sub_two_int(value, sub):
    return int((value - sub))


@register.filter(name='sum_two_int')
def sum_two_int(value, sum):
    return int((value + sum))


@register.filter
def to_jalali_date(date):
    return date2jalali(date).strftime('%Y/%m/%d')


@register.filter
def to_jalali_datetime(date):
    return datetime2jalali(date).strftime('%Y/%m/%d %H:%M:%S')
