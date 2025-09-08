from django.db import models
from django.contrib.auth import get_user_model

from shop.models import Product, Variant

from shipping.models import Province, City

User = get_user_model()



class Order(models.Model):
    STATUS_CHOICES = (
        ('pending', 'در حال پردازش'),
        ('confirmed', 'تایید شده'),
        ('packaging', 'در حال بسته بندی'),
        ('delivered_to_post', 'تحویل به پست'),
        ('completed', 'کامل شده'),
        ('canceled', 'کنسل شده'),
        ('refunded', 'استرداد'),
        ('not_paid', 'پرداخت نشده'),
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='کاربر')
    order_code = models.CharField(max_length=20, unique=True, editable=False, verbose_name='کد سفارش')
    first_name = models.CharField(max_length=100, verbose_name='نام دریافت کننده')
    last_name = models.CharField(max_length=100, verbose_name='نام خانوادگی دریافت کننده')
    phone = models.CharField(max_length=11, verbose_name='شماره تماس دریافت کننده')
    province = models.ForeignKey(Province, on_delete=models.CASCADE, verbose_name='استان')
    city = models.ForeignKey(City, on_delete=models.CASCADE, verbose_name='شهر')
    address = models.CharField(max_length=250, verbose_name='آدرس')
    post_code = models.PositiveBigIntegerField(null=True, blank=True, verbose_name='کد پستی')
    discount = models.PositiveBigIntegerField(null=True, blank=True, verbose_name='تخفیف')
    coupon = models.PositiveBigIntegerField(null=True, blank=True, verbose_name='کوپن')
    total = models.PositiveBigIntegerField(null=True, blank=True, verbose_name='قیمت کل')
    admin_note = models.CharField(max_length=150, null=True, blank=True, verbose_name='یادداشت ادمین')
    track_code = models.CharField(max_length=255, null=True, blank=True, verbose_name='کد رهگیری سفارش')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='not_paid', verbose_name='وضعیت')
    is_paid = models.BooleanField(default=False, verbose_name='پرداخت شده / نشده')
    shipping_price = models.PositiveBigIntegerField(null=True, blank=True,
                                                    verbose_name='هزینه حمل و نقل')
    weight = models.IntegerField(default=0, null=True, blank=True, verbose_name='وزن به گرم')
    tax_price = models.PositiveBigIntegerField(null=True, blank=True,
                                               verbose_name='مالیات')
    latitude = models.FloatField(null=True, blank=True, default=0.0, verbose_name='طول جغرافیایی')
    longitude = models.FloatField(null=True, blank=True, default=0.0, verbose_name='عرض جغرافیایی')
    created_date = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ثبت')
    updated_date = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ بروزرسانی')
    expire_date = models.DateTimeField(null=True, blank=True, verbose_name='تاریخ انقضا')

    def __str__(self):
        return self.user.full_name

    class Meta:
        verbose_name = 'سفارش'
        verbose_name_plural = 'سفارش ها'

    @property
    def total(self):
        total = int(sum(item.get_price() for item in self.item_orders.all()))

        if self.shipping_price:
            total += int(self.shipping_price)
        # total += self.tax_price
        if self.discount:
            total = int(total - int(self.discount))

        if self.coupon:
            total = int(total - int(self.coupon))

        return total

    def get_day_total(self):
        day_total = sum(item.get_day_price() for item in self.item_orders.all())
        day_total += self.shipping_price
        if self.discount:
            discount_price = (self.discount / 100) * day_total
            return int(day_total - discount_price)
        return day_total

    def get_day_total_for_user(self):
        day_total = sum(item.get_day_price() for item in self.item_orders.all())
        day_total += self.shipping_price
        if self.discount:
            discount_price = (self.discount / 100) * day_total
            return int(day_total - discount_price)
        return day_total

    def total_without_shipping(self):
        total = sum(item.get_price() for item in self.item_orders.all())
        return total

    def raw_total(self):
        total = sum(item.get_price() for item in self.item_orders.all())
        return total


    def update_total(self, price):
        t = self.total - price
        return t

    def number_of_items(self):
        s = 0
        for item in self.item_orders.all():
            s += item.quantity
        return s

    def get_tax_percent(self):
        total = int(sum(item.get_price() for item in self.item_orders.all()))
        total = total * (5 / 100)
        return int(total)

    def get_full_name(self):
        return f'{self.first_name} {self.last_name}'

    def get_address(self):
        return f'{self.province.name} {self.city.name} {self.address}'

class ItemOrder(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='item_orders',
                              verbose_name='سفارش')
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='کاربر')
    variant = models.ForeignKey(Variant, null=True, blank=True, on_delete=models.CASCADE, verbose_name='نوع محصول')
    variable_type_1 = models.CharField(max_length=255, null=True, blank=True, verbose_name='نوع متغیر اول')
    variable_1 = models.CharField(max_length=200, null=True, blank=True, verbose_name='متغیر اول')
    variable_type_2 = models.CharField(max_length=255, null=True, blank=True, verbose_name='نوع متغیر دوم')
    variable_2 = models.CharField(max_length=200, null=True, blank=True, verbose_name='متغیر دوم')
    guarantee_variant = models.CharField(max_length=200, null=True, blank=True, verbose_name='گارانتی')
    unit_price = models.PositiveBigIntegerField(null=True, blank=True,
                                     verbose_name='قیمت واحد خام')
    unit_price_with_discount = models.PositiveBigIntegerField(null=True, blank=True,
                                                   verbose_name='قیمت واحد با تخفیف')
    discount = models.PositiveBigIntegerField(null=True, blank=True, verbose_name='تخفیف')
    quantity = models.IntegerField(default=0, null=True, blank=True, verbose_name='تعداد')
    price = models.PositiveBigIntegerField(null=True, blank=True, verbose_name='قیمت تمام شده')
    created_date = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ثبت')

    def __str__(self):
        return self.user.full_name

    class Meta:
        verbose_name = 'جزییات سفارش'
        verbose_name_plural = 'جزییات سفارش ها'

    def get_price(self):
        price = int(self.price * self.quantity)
        return price

    def get_total(self):
        total = (self.price * self.quantity) - (self.discount)
        return total

    def get_day_price(self):
        return self.variant.total_price * self.quantity

    @property
    def title(self):
        return self.variant.product.title

    title.fget.short_description = 'نام محصول'

    def unit_price_discount(self):
        if not self.discount:
            return self.unit_price
        elif self.discount:
            total = (self.unit_price * self.discount) / 100
            return int(self.unit_price - total)

    unit_price_discount.short_description = 'قیمت واحد با تخفیف'

    def sub_total(self):
        if self.price and self.quantity:
            sub_total = int(self.price * self.quantity)
            return sub_total
        else:
            return None

    sub_total.short_description = 'قیمت تمام شده'
