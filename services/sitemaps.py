from django.contrib.sitemaps import Sitemap
from django.shortcuts import reverse
from blog.models import Article
from shop.models import Product, Category, Brand


class StaticViewSitemap(Sitemap):
    changefreq = "daily"
    priority = 0.5

    def items(self):
        return [
            'shop:index',
            'shop:about-us',
            'shop:contact-us',
            'shop:faq',
            'shop:rules',
            'shop:pay-methods',
            'blog:index',
        ]

    def location(self, item):
        return reverse(item)


class ProductViewSitemap(Sitemap):
    changefreq = "daily"
    priority = 0.5

    def items(self):
        return Product.objects.get_all_published_products()

    def lastmod(self, product):
        return product.updated_date


class CategoryViewSitemap(Sitemap):
    changefreq = "hourly"
    priority = 1

    def items(self):
        return Category.objects.get_all_active_categories()

    def lastmod(self, item):
        return item.updated_date


class BrandViewSitemap(Sitemap):
    changefreq = "daily"
    priority = 0.5

    def items(self):
        return Brand.objects.get_all_active_brands()

    def lastmod(self, item):
        return item.updated_date


class ArticleViewSitemap(Sitemap):
    changefreq = "daily"
    priority = 0.8

    def items(self):
        return Article.objects.get_all_active_articles()

    def lastmod(self, item):
        return item.updated_date
