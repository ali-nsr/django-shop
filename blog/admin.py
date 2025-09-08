from django.contrib import admin

from .models import Article,Category,Tag,ArticleViews


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ('title', 'image_tag', 'thumbnail_tag')
    filter_horizontal = ('categories', 'tags',)
    readonly_fields = ('views_count',)
    search_fields = ('title', 'slug',)
    list_filter = ('is_special',)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('title','parent',)


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    ...

@admin.register(ArticleViews)
class ArticleViewsAdmin(admin.ModelAdmin):
    ...
