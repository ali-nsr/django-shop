from django.db import models
from django.db.models import F, OuterRef, Subquery, Min, Value, JSONField, Count, Avg, Q
from django.db.models.functions import Coalesce
from django.contrib.postgres.aggregates import JSONBAgg
from django.db.models.functions.comparison import JSONObject
from django.shortcuts import reverse, get_object_or_404
from django.utils.html import format_html
from django.contrib.auth import get_user_model
from django.core.cache import cache
from ckeditor_uploader.fields import RichTextUploadingField
from smart_selects.db_fields import ChainedForeignKey

User = get_user_model()


class ProductManager(models.Manager):
    def get_all_published_products(self):
        return self.filter(is_published=True)

    def get_published_products(self):
        return self.filter(is_published=True).order_by('-created_date')[:10]

    def get_latest_products(self):
        qs = self.filter(is_published=True).annotate(
            comments_count=Count('comments'),
            cheapest_price=Min('product_variant__total_price')
        ).values(
            'id', 'title', 'slug', 'thumbnail', 'image_alt', 'comments_count', 'cheapest_price'
        ).order_by('-created_date')[:10]

        res = cache.get_or_set(
            'latest_products_index',
            lambda: list(qs),
            timeout=28800,
        )
        return res

    def get_recommended_products(self):
        qs = self.filter(is_recommended=True).annotate(
            comments_count=Count('comments'),
            cheapest_price=Min('product_variant__total_price')
        ).values(
            'id', 'title', 'slug', 'thumbnail', 'image_alt', 'discount_date', 'comments_count', 'cheapest_price'
        ).order_by('-created_date')[:10]

        res = cache.get_or_set(
            'recommended_products_index',
            lambda: list(qs),
            timeout=28800,
        )

        return res

    def get_products_of_category(self, category_slug):
        qs = self.filter(is_published=True, categories__slug=category_slug).annotate(
            cheapest_price=Min('product_variant__total_price'),
            cheapest_unit_price=Min('product_variant__unit_price'),
            cheapest_discount=Min('product_variant__discount')
        ).values(
            'id', 'title', 'slug', 'thumbnail', 'image_alt', 'cheapest_price', 'cheapest_unit_price',
            'cheapest_discount'
        ).order_by('-id')

        res = cache.get_or_set(
            f'get_products_of_category:{category_slug}',
            lambda: list(qs),
            timeout=28800,
        )

        return res

    def get_discount_products(self):
        qs = (
            self.filter(is_published=True, product_variant__discount__gt=0)
            .annotate(
                cheapest_price=Min('product_variant__total_price'),
                cheapest_unit_price=Min('product_variant__unit_price'),
                cheapest_discount=Min('product_variant__discount'),
                specifications=Coalesce(
                    JSONBAgg(
                        JSONObject(
                            id=F('product_specifications__id'),
                            title=F('product_specifications__title'),
                            characteristic=F('product_specifications__characteristic'),
                        ),
                        filter=Q(product_specifications__isnull=False),
                        distinct=True,
                    ),
                    Value([], output_field=JSONField()),
                ),
            )
            .values(
                'id', 'title', 'slug', 'thumbnail', 'image_alt',
                'discount_date', 'cheapest_price', 'cheapest_unit_price', 'cheapest_discount', 'specifications',
            )
            .order_by('-id')[:8]
        )

        return cache.get_or_set(
            'get_discount_products_index',
            lambda: list(qs),
            timeout=28800,
        )

    def get_most_sell_products(self):
        qs = self.filter(is_published=True).annotate(
            cheapest_price=Min('product_variant__total_price'),
        ).values(
            'id', 'title', 'slug', 'thumbnail', 'image_alt', 'cheapest_price',
        ).order_by('-sells', '-created_date')[:9]

        res = cache.get_or_set(
            'get_most_sell_products_index',
            lambda: list(qs),
            timeout=28800,
        )
        return res


class Product(models.Model):
    PRODUCT_TYPE_CHOICES = (
        ('simple', 'محصول ساده'),
        ('variable', 'محصول متغیر'),
    )
    title = models.CharField(max_length=255, verbose_name='عنوان')
    en_title = models.CharField(max_length=255, verbose_name='عنوان انگلیسی')
    slug = models.SlugField(max_length=255, unique=True, verbose_name='آدرس URL')
    categories = models.ManyToManyField('Category', related_name='products_category',
                                        verbose_name='دسته بندی')
    tags = models.ManyToManyField('Tag', related_name='products_tag', verbose_name='تگ ها')
    brand = models.ForeignKey('Brand', on_delete=models.CASCADE, related_name='brand_products', verbose_name='برند')
    weight = models.PositiveIntegerField(default=0, help_text='وزن به گرم', verbose_name='وزن')
    short_description = models.TextField(verbose_name='توضیحات کوتاه')
    description = RichTextUploadingField(verbose_name='توضیحات')
    image = models.ImageField(upload_to='images/%Y/%m/%d',
                              verbose_name='تصویر')
    thumbnail = models.ImageField(upload_to='thumbnails/%Y/%m/%d',
                                  verbose_name='تصویر بند انگشتی')
    image_alt = models.CharField(max_length=255, verbose_name='متن جایگزین تصویر')
    is_available = models.BooleanField(default=True, verbose_name='موجود')
    is_published = models.BooleanField(default=True, verbose_name='انتشار')
    is_recommended = models.BooleanField(default=False, verbose_name='پیشنهادی')
    product_type = models.CharField(max_length=100, choices=PRODUCT_TYPE_CHOICES, default='simple',
                                    verbose_name='نوع محصول')
    sells = models.PositiveIntegerField(default=0, verbose_name='فروش ها')
    favourites = models.ManyToManyField(User, blank=True, related_name='favourite_products',
                                        verbose_name='مورد علاقه ها')
    meta_title = models.CharField(max_length=255, verbose_name='عنوان متا')
    meta_description = models.TextField(max_length=300, verbose_name='توضیحات متا')
    discount_date = models.DateTimeField(null=True, blank=True, verbose_name='تاریخ پایان تخفیف')
    created_date = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ثبت')
    updated_date = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    objects = ProductManager()

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = 'محصول'
        verbose_name_plural = 'محصول ها'

    def avg_rates(self):
        return int(Comment.objects.filter(status='approved').aggregate(avg=Avg('rate'))['avg'])

    def avg_review(self):
        reviews = Comment.objects.filter(product=self).aggregate(mean=Avg('rate'))
        avg = 0
        if reviews['mean'] is not None:
            avg = float(reviews['mean'])
        return avg

    def image_tag(self):
        return format_html('<img width=100 height=100 style="border-radius: 10px;" src="{}">'.format(self.image.url))

    image_tag.short_description = 'تصویر'

    def get_absolute_url(self):
        return reverse('shop:detail', args=[self.slug])

    def get_cheapest_variant(self):
        variants = Variant.objects.filter(product=self).values('unit_price', 'total_price').order_by('total_price')[0]
        return variants

    def get_comments_count(self):
        comments = Comment.objects.filter(product=self).count()
        return comments

    def get_product_categories(self):
        qs = self.categories.all().values('title', 'slug')
        res = cache.get_or_set(
            f'get_product_categories:{self.slug}',
            lambda: list(qs),
            timeout=28800,
        )
        return res

    def get_product(self):
        obj = get_object_or_404(Product, slug=self.slug)
        res = cache.get_or_set(
            f'get_product:{self.slug}',
            obj,
            timeout=28800,
        )
        return res


class CategoryManager(models.Manager):
    def get_all_active_categories(self):
        return self.filter(is_active=True)

    def all_actives(self):
        return self.filter(is_active=True)

    def get_main_categories(self):
        qs = self.filter(is_active=True, is_special=True).values('title', 'slug', 'image')
        res = cache.get_or_set(
            'main_categories_index',
            lambda: list(qs),
            timeout=28800,
        )
        return res


class Category(models.Model):
    parent = models.ForeignKey('self', null=True, blank=True, on_delete=models.CASCADE,
                               related_name='children', verbose_name='زیر دسته')
    title = models.CharField(max_length=255, verbose_name='عنوان')
    slug = models.SlugField(max_length=255, unique=True, verbose_name='آدرس  URL')
    position = models.IntegerField(unique=True, null=True, blank=True, verbose_name='موقعیت')
    icon = models.CharField(max_length=255, null=True, blank=True,
                            help_text='فقط برای دسته بندی مادر تکمیل شود. مثلا: fa-shopping-cart',
                            verbose_name='عکس icon')
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    is_special = models.BooleanField(default=False, help_text='نمایش محصولات این دسته بندی در صفحه اصلی',
                                     verbose_name='مخصوص')
    image = models.FileField(upload_to='category/%Y/%m/%d', null=True, blank=True,
                             help_text='png format, 80x80 px',
                             verbose_name='تصویر')
    meta_title = models.CharField(max_length=255, verbose_name='عنوان متا')
    meta_description = models.TextField(max_length=300, verbose_name='توضیحات متا')
    landing = RichTextUploadingField(null=True, blank=True, verbose_name='لندینگ')
    created_date = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ثبت')
    updated_date = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    objects = CategoryManager()

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = 'دسته بندی'
        verbose_name_plural = 'دسته بندی ها'
        ordering = ['-parent__id']

    def get_absolute_url(self):
        return reverse('shop:category-list', args=[self.slug])


class TagManager(models.Manager):
    def all_actives(self):
        return self.filter(is_active=True)


class Tag(models.Model):
    title = models.CharField(max_length=150, verbose_name='عنوان')
    slug = models.SlugField(max_length=255, unique=True, allow_unicode=True, verbose_name='آدرس URL')
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    meta_title = models.CharField(max_length=255, verbose_name='عنوان متا')
    meta_description = models.TextField(max_length=300, verbose_name='توضیحات متا')
    landing = RichTextUploadingField(null=True, blank=True, verbose_name='لندیگ')
    created_date = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ثبت')
    updated_date = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    objects = TagManager()

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = 'تگ'
        verbose_name_plural = 'تگ ها'

    def get_absolute_url(self):
        return reverse('store:tag_list', args=[self.slug])


class BrandManager(models.Manager):
    def get_all_active_brands(self):
        return self.filter(is_active=True)

    def all_actives(self):
        return self.filter(is_active=True)

    def get_special_brands(self):
        qs = self.filter(is_active=True, is_special=True).values('id', 'image', 'slug')
        res = cache.get_or_set(
            'brands_index',
            lambda: list(qs),
            timeout=28800,
        )
        return res


class Brand(models.Model):
    title = models.CharField(max_length=100, verbose_name='عنوان')
    slug = models.SlugField(max_length=200, unique=True, allow_unicode=True, verbose_name='آدرس URL')
    image = models.ImageField(upload_to='brand/%Y/%m/%d', null=True, blank=True, verbose_name='تصویر')
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    is_special = models.BooleanField(default=False, help_text='نمایش این برند در صفحه اصلی',
                                     verbose_name='مخصوص')
    meta_title = models.CharField(max_length=255, verbose_name='عنوان متا')
    meta_description = models.TextField(max_length=300, verbose_name='توضیحات متا')
    landing = RichTextUploadingField(null=True, blank=True, verbose_name='لندینگ')
    created_date = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ثبت')
    updated_date = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    objects = BrandManager()

    class Meta:
        verbose_name = 'برند'
        verbose_name_plural = 'برند ها'

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('shop:brand-list', args=[self.slug])


class Gallery(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name='محصول')
    image = models.ImageField(upload_to='gallery/%Y/%m/%d', verbose_name='تصویر')

    def __str__(self):
        return self.product.title

    class Meta:
        verbose_name = 'تصویر گالری'
        verbose_name_plural = 'گالری'

    def image_tag(self):
        return format_html('<img width=100 height=100 style="border-radius: 10px;" src="{}">'.format(self.image.url))

    image_tag.short_description = 'تصویر'


class SpecificationManager(models.Manager):
    def latest(self):
        return self.all()[:8]


class Specification(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='product_specifications',
                                verbose_name='محصول')
    title = models.CharField(max_length=150, blank=True, null=True, verbose_name='عنوان')
    characteristic = models.CharField(max_length=150, blank=True, null=True, verbose_name='مشخصه')

    objects = SpecificationManager()

    class Meta:
        verbose_name = 'مشخصات محصول'
        verbose_name_plural = 'مشخصات محصول ها'
        ordering = ['title']

    def __str__(self):
        if self.title:
            return self.title
        else:
            return '---'


class Comment(models.Model):
    COMMENT_STATUS_CHOICES = (
        ('pending', 'در انتظار تایید'),
        ('approved', 'تایید شده'),
        ('not_approved', 'تایید نشده'),
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='comments', verbose_name='کاربر')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='comments', verbose_name='محصول')
    first_name = models.CharField(max_length=100, verbose_name='نام')
    last_name = models.CharField(max_length=100, verbose_name='نام خانوادگی')
    text = models.TextField(verbose_name='متن')
    rate = models.PositiveIntegerField(default=5, verbose_name='امتیاز')
    admin_reply = models.TextField(null=True, blank=True, verbose_name='پاسخ ادمین')
    status = models.CharField(max_length=20, choices=COMMENT_STATUS_CHOICES, default='pending',
                              verbose_name='وضعیت')
    created_date = models.DateTimeField(verbose_name='تاریخ ثبت')

    def __str__(self):
        return self.product.title

    class Meta:
        verbose_name = 'کامنت'
        verbose_name_plural = 'کامنت ها'


class VariableType1(models.Model):
    title = models.CharField(max_length=255, unique=True, verbose_name='عنوان')

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = 'نوع محصول متغیر اول'
        verbose_name_plural = 'انواع محصول متغیر اول'


class Variable1(models.Model):
    variable_type_1 = models.ForeignKey(VariableType1, on_delete=models.CASCADE, verbose_name='نوع محصول اول')
    title = models.CharField(max_length=255, verbose_name='متغیر اول')

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = 'متغیر اول'
        verbose_name_plural = 'متغیر های اول'


class VariableType2(models.Model):
    title = models.CharField(max_length=255, unique=True, verbose_name='عنوان')

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = 'نوع محصول متغیر دوم'
        verbose_name_plural = 'انواع محصول متغیر دوم'


class Variable2(models.Model):
    variable_type_2 = models.ForeignKey(VariableType2, on_delete=models.CASCADE, verbose_name='نوع محصول دوم')
    title = models.CharField(max_length=255, verbose_name='متغیر دوم')

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = 'متغیر دوم'
        verbose_name_plural = 'متغیر های دوم'


class Guarantee(models.Model):
    title = models.CharField(max_length=255, verbose_name='نام گارانتی')

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = 'گارانتی'
        verbose_name_plural = 'گارانتی ها'


class VariantManager(models.Manager):
    def get_cheap_active_variant(self):
        return self.filter(is_available=True).order_by('total_price').first()

    def cheapest_variant(self):
        return self.filter(is_available=True).first()

    def cheapest_variant_but_not_available(self):
        return self.all().order_by('total_price').first()

    def get_discount_variants(self):
        res = list(
            self.filter(discount__gt=0).values('unit_price', 'total_price').distinct('product'))[::-1]
        print(res)
        return res


class Variant(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='product_variant',
                                verbose_name='محصول')
    variable_type_1 = models.ForeignKey(VariableType1, on_delete=models.CASCADE, blank=True, null=True,
                                        verbose_name='نوع متغیر اول')
    variable_variant_1 = ChainedForeignKey(
        Variable1,
        chained_field='variable_type_1',
        chained_model_field='variable_type_1',
        show_all=False,
        auto_choose=True,
        sort=True, blank=True, null=True,
        verbose_name='متغیر اول')
    variable_type_2 = models.ForeignKey(VariableType2, related_name='variants_2', on_delete=models.CASCADE, blank=True,
                                        null=True,
                                        verbose_name='نوع متغیر دوم')
    variable_variant_2 = ChainedForeignKey(
        Variable2,
        chained_field='variable_type_2',
        chained_model_field='variable_type_2',
        show_all=False,
        auto_choose=True,
        sort=True, blank=True, null=True,
        verbose_name='متغیر دوم')
    guarantee_variant = models.ForeignKey(Guarantee, on_delete=models.CASCADE, blank=True, null=True,
                                          verbose_name='گارانتی')
    amount = models.PositiveIntegerField(default=0, verbose_name='تعداد')
    is_available = models.BooleanField(default=True, verbose_name='موجود')
    aed_unit_price = models.DecimalField(max_digits=100, decimal_places=2, blank=True, null=True,
                                         verbose_name='قیمت واحد به درهم')
    unit_price = models.PositiveBigIntegerField(default=0, verbose_name='قیمت واحد')
    discount = models.PositiveBigIntegerField(default=0, verbose_name='تخفیف')
    total_price = models.PositiveBigIntegerField(blank=True, null=True,
                                                 verbose_name='قیمت کل')

    objects = VariantManager()

    def __str__(self):
        return f'{self.product.title}'

    class Meta:
        verbose_name = 'نوع محصول'
        verbose_name_plural = 'انواع محصولات'

    def discounted_price(self):
        res = 100 * (self.unit_price - self.discount) // self.unit_price
        return 100 - res

    def image_tag(self):
        return format_html(
            '<img width=100 height=100 style="border-radius: 10px;" src="{}">'.format(self.product.image.url)
        )

    image_tag.short_description = 'تصویر'


    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        last_exchange = ExchangePrice.objects.last()
        aed_price_now = last_exchange.aed_to_toman


        final_unit_price = aed_price_now * self.aed_unit_price
        self.unit_price = final_unit_price
        if not self.discount:
            self.total_price = final_unit_price
        else:
            price = final_unit_price - self.discount
            self.total_price = price
        super().save(*args, **kwargs)


class SliderManager(models.Manager):

    def get_all_active_sliders(self):
        res = cache.get_or_set(
            'sliders_index',
            lambda: list(
                self.filter(is_active=True).values(
                    'sub_title', 'title', 'link', 'image'
                ).order_by('-id')
            ),
            timeout=28800
        )
        return res


class Slider(models.Model):
    sub_title = models.CharField(max_length=100, verbose_name='عنوان فرعی')
    title = models.CharField(max_length=100, verbose_name='عنوان')
    link = models.URLField(verbose_name='لینک')
    image = models.ImageField(upload_to='slider/%Y/%m/%d/', verbose_name='تصویر')
    is_active = models.BooleanField(default=True, verbose_name='فعال')

    objects = SliderManager()

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = 'اسلایدر'
        verbose_name_plural = 'اسلایدر ها'


class Contact(models.Model):
    full_name = models.CharField(max_length=100, verbose_name='نام و نام خانوادگی')
    text = models.TextField(verbose_name='متن')
    phone = models.CharField(max_length=11, verbose_name='شماره تماس')
    created_date = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ثبت')

    def __str__(self):
        return self.full_name

    class Meta:
        verbose_name = 'تماس با ما'
        verbose_name_plural = 'تماس با ما'



class ExchangePrice(models.Model):
    aed_to_toman = models.PositiveBigIntegerField(verbose_name='قیمت درهم به تومان')
    created_date = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ثبت')

    def __str__(self):
        return f'{self.aed_to_toman}'

    class Meta:
        verbose_name = 'قیمت درهم'
        verbose_name_plural = 'قیمت های درهم'
