from django.contrib import admin

from .models import *

class GalleryInline(admin.TabularInline):
    model = Gallery
    extra = 0


class CategoryAdmin(admin.ModelAdmin):
    list_display = (
        'title', 'parent', 'position', 'is_active',
    )


class TagAdmin(admin.ModelAdmin):
    list_display = (
        'title', 'created_date', 'updated_date'
    )


class BrandAdmin(admin.ModelAdmin):
    list_display = (
        'title', 'is_active',
    )
    search_fields = ('title', 'slug',)

    def get_search_results(self, request, queryset, search_term):
        queryset = Brand.objects.filter(is_active=True)
        return super().get_search_results(request, queryset, search_term)


class Variable1Admin(admin.ModelAdmin):
    list_display = (
        'title',
    )


class Variable2Admin(admin.ModelAdmin):
    list_display = (
        'title',
    )


class VariableType1Admin(admin.ModelAdmin):
    list_display = (
        'title',
    )


class VariableType2Admin(admin.ModelAdmin):
    list_display = (
        'title',
    )


class GuaranteeAdmin(admin.ModelAdmin):
    list_display = (
        'title',
    )


class SpecificationsInline(admin.TabularInline):
    model = Specification
    extra = 0
    max_num = 8

    def category_to_str(self, obj):
        return [category.title for category in obj.category.get_published_categories().all()]

    category_to_str.short_description = 'دسته بندی'


class ProductVariantInline(admin.TabularInline):
    model = Variant
    extra = 0

    def category_to_str(self, obj):
        return [category.title for category in obj.category.get_published_categories().all()]

    category_to_str.short_description = 'دسته بندی'


class VariantAdmin(admin.ModelAdmin):
    list_display = (
        'product', 'amount', 'unit_price', 'discount', 'is_available', 'image_tag', 'total_price',
    )
    search_fields = ('product__title',)
    list_editable = ('unit_price', 'discount', 'is_available',)
    readonly_fields = ('total_price',)


class ProductAdmin(admin.ModelAdmin):
    list_display = (
        'title', 'is_published', 'category_to_str', 'image_tag', 'brand',
    )
    inlines = (ProductVariantInline, GalleryInline, SpecificationsInline,)
    prepopulated_fields = {'slug': ('en_title',), }
    filter_horizontal = ('categories', 'tags',)
    search_fields = ('title', 'en_title',)
    list_filter = ('brand', 'is_published',)
    list_editable = ('is_published',)
    autocomplete_fields = ('brand',)
    list_per_page = 25


    def category_to_str(self, obj):
        return [category.title for category in obj.categories.all_actives()]

    category_to_str.short_description = 'دسته بندی'

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == "seller":
            kwargs["queryset"] = User.objects.filter(is_seller=True)
        return super().formfield_for_foreignkey(db_field, request, **kwargs)


admin.site.register(Product, ProductAdmin)
admin.site.register(Category, CategoryAdmin)
admin.site.register(Tag, TagAdmin)
admin.site.register(Brand, BrandAdmin)
admin.site.register(Gallery)
admin.site.register(Comment)
admin.site.register(Slider)
admin.site.register(Specification)
admin.site.register(VariableType1, VariableType1Admin)
admin.site.register(Variable1, Variable1Admin)
admin.site.register(Guarantee, GuaranteeAdmin)
admin.site.register(Variant, VariantAdmin)
admin.site.register(Variable2, Variable2Admin)
admin.site.register(VariableType2, VariableType2Admin)
admin.site.register(Contact)
admin.site.register(ExchangePrice)

