from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class Coupon(models.Model):
    code = models.CharField(max_length=100, unique=True, verbose_name='کد تخفیف')
    min_order_price = models.PositiveBigIntegerField(default=0,
                                                     verbose_name='حداقل قیمت سفارش')
    discount_price = models.PositiveBigIntegerField(default=0, verbose_name='تخفیف به تومان')
    is_active = models.BooleanField(default=False, verbose_name='فعال')
    start_date = models.DateTimeField(verbose_name='تاریخ شروع')
    end_date = models.DateTimeField(verbose_name='تاریخ پایان')
    users = models.ManyToManyField(User, blank=True, related_name='coupons',
                                   help_text='کاربرانی که از این کد تخفیف استفاده کرده اند', verbose_name='کاربران')

    def __str__(self):
        return self.code

    class Meta:
        verbose_name = 'کوپن'
        verbose_name_plural = 'کوپن ها'
