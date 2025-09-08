from django.db import models
from django.contrib.auth import get_user_model
from django.shortcuts import reverse
from django.utils.html import format_html
from django.core.cache import cache

from django.utils.timezone import now, timedelta

from ckeditor_uploader.fields import RichTextUploadingField

User = get_user_model()


class CategoryManager(models.Manager):
    def get_active_categories(self):
        return self.filter(is_active=True)


class Category(models.Model):
    parent = models.ForeignKey('self', on_delete=models.CASCADE, related_name='children', blank=True, null=True,
                               verbose_name='زیر دسته')
    title = models.CharField(max_length=255, verbose_name='عنوان')
    slug = models.SlugField(max_length=255, unique=True, allow_unicode=True, verbose_name='آدرس URL')
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    meta_title = models.CharField(max_length=255, verbose_name='عنوان متا')
    meta_description = models.TextField(verbose_name='توضیحات متا')
    meta_keywords = models.TextField(max_length=300, null=True, blank=True, verbose_name='کلمه های کلیدی')

    objects = CategoryManager()

    class Meta:
        verbose_name = 'دسته بندی'
        verbose_name_plural = 'دسته بندی ها'

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('blog:blog_category_list', args=[self.slug])


class Tag(models.Model):
    title = models.CharField(max_length=255, blank=True, null=True, verbose_name='عنوان')
    slug = models.SlugField(max_length=255, unique=True, allow_unicode=True, verbose_name='آدرس URL')
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    meta_title = models.CharField(max_length=255, verbose_name='عنوان متا')
    meta_description = models.TextField(verbose_name='توضیحات متا')
    meta_keywords = models.TextField(max_length=300, null=True, blank=True, verbose_name='کلمه های کلیدی')

    class Meta:
        verbose_name = 'تگ'
        verbose_name_plural = 'تگ ها'

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('blog:blog_tag_list', args=[self.slug])


class ArticleManager(models.Manager):
    def get_all_active_articles(self):
        return self.filter(is_active=True).order_by('-created_date')

    def get_active_articles(self):
        return self.filter(is_active=True).order_by('-created_date')

    def get_latest_articles(self):
        qs = self.filter(is_active=True, is_special=True).values(
            'title', 'slug', 'thumbnail', 'short_description', 'created_date'
        ).order_by('-id')[:6]
        res = cache.get_or_set(
            'latest_articles_index',
            lambda: list(qs),
            timeout=28800,
        )
        return res

    def month_most_visited(self):
        last_month = now() - timedelta(days=30)
        res = self.filter(articleviews__created_date__gte=last_month).order_by('-created_date')[:3]
        return res

    def get_special_articles(self):
        return self.filter(is_active=True, is_special=True).order_by('-updated_date')[:5]



class Article(models.Model):
    author = models.ForeignKey(User, on_delete=models.SET_NULL, blank=True, null=True, verbose_name='نویسنده')
    title = models.CharField(max_length=255, verbose_name='عنوان')
    slug = models.SlugField(max_length=255, unique=True, allow_unicode=True, verbose_name='آدرس url')
    image = models.ImageField(upload_to='blog/images/%Y/%m/%d', help_text='880x450 pixel', verbose_name='تصویر')
    thumbnail = models.ImageField(upload_to='blog-thumbnail/%Y/%m/%d', null=True, blank=True,
                                  verbose_name='تصویر بند انگشتی')
    image_alt = models.CharField(max_length=255, verbose_name='متن جایگزین تصویر')
    categories = models.ManyToManyField(Category, related_name='article', blank=True, verbose_name='دسته بندی')
    tags = models.ManyToManyField(Tag, related_name='article', blank=True, verbose_name='تگ / برچسب')
    short_description = models.TextField(verbose_name='توضیحات کوتاه')
    content = RichTextUploadingField(verbose_name='محتوا')
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    is_special = models.BooleanField(default=False, verbose_name='مخصوص')
    meta_title = models.CharField(max_length=255, verbose_name='عنوان متا')
    meta_description = models.TextField(verbose_name='توضیحات متا')
    meta_keywords = models.TextField(max_length=300, null=True, blank=True, verbose_name='کلمه های کلیدی')
    views_count = models.BigIntegerField(default=0, verbose_name='تعداد بازدید ها')
    created_date = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ثبت')
    updated_date = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    objects = ArticleManager()

    class Meta:
        verbose_name = 'مقاله'
        verbose_name_plural = 'مقالات'

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('blog:article-detail', args=[self.slug])

    def image_tag(self):
        return format_html('<img width=100 height=100 style="border-radius: 10px;" src="{}">'.format(self.image.url))

    image_tag.short_description = 'تصویر'

    def thumbnail_tag(self):
        if self.thumbnail:
            return format_html(
                '<img width=100 height=100 style="border-radius: 10px;" src="{}">'.format(self.thumbnail.url))
        else:
            return format_html('<img width=100 height=100 style="border-radius: 10px;" src="/static/image/user.png">')

    thumbnail_tag.short_description = 'thumbnail'

    def comments_count(self):
        res = Comment.objects.filter(article=self).count()
        return res


class ArticleViews(models.Model):
    ip = models.CharField(verbose_name='IP')
    user_agent = models.TextField(verbose_name='User Agent')
    article = models.ForeignKey(Article, on_delete=models.CASCADE, verbose_name='مقاله')
    created_date = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ثبت')

    class Meta:
        verbose_name = 'بازدید مقاله'
        verbose_name_plural = 'بازدید های مقالات'

    def __str__(self):
        return self.article.title


class Comment(models.Model):
    STATUS_CHOICES = (
        ('need_to_approve', 'در انتظار تایید'),
        ('approved', 'تایید شده'),
        ('not_approved', 'تایید نشده'),
    )
    parent = models.ForeignKey('self', on_delete=models.CASCADE, related_name='children', null=True,
                               blank=True,
                               verbose_name='پاسخ به کامنت')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='user_article_comments', verbose_name='کاربر')
    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name='article_comments',
                                verbose_name='مقاله')
    text = models.TextField(verbose_name='کامنت')
    status = models.CharField(max_length=100, choices=STATUS_CHOICES, default='need_to_approve', verbose_name='وضعیت')
    created_date = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ثبت')

    def __str__(self):
        return self.user.phone

    class Meta:
        verbose_name = 'کامنت'
        verbose_name_plural = 'کامنت ها'
