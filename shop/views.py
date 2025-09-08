from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import render, get_object_or_404, redirect
from django.http.response import JsonResponse
from django.contrib import messages
from django.views.generic import ListView, TemplateView
from django.utils import timezone
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from django.core.cache import cache
from urllib.parse import urlencode
import functools
import operator

from .models import Product, Variant, Category, Slider, Comment, Contact, Brand
from .filters import ProductFilter
from blog.models import Article
from services.decorators import has_admin_access

from django.views.decorators.vary import vary_on_cookie


def index(request):
    sliders = Slider.objects.get_all_active_sliders()
    main_categories = Category.objects.get_main_categories()
    recommended_products = Product.objects.get_recommended_products()
    brands = Brand.objects.get_special_brands()
    latest_products = Product.objects.get_latest_products()
    latest_articles = Article.objects.get_latest_articles()
    discount_products = Product.objects.get_discount_products()
    most_sell_products = Product.objects.get_most_sell_products()

    context = {
        'sliders': sliders,
        'main_categories': main_categories,
        'recommended_products': recommended_products,
        'brands': brands,
        'discount_products': discount_products,
        'most_sell_products': most_sell_products,
        'latest_products': latest_products,
        'latest_articles': latest_articles,
    }
    return render(request, 'shop/index.html', context)


def detail(request, slug):
    product = get_object_or_404(Product, slug=slug)

    if request.method == 'POST':
        variant = Variant.objects.filter(product__slug=slug)
        var_id = request.POST.get('select')
        variants = Variant.objects.get(id=var_id)
        guarantees = Variant.objects.filter(
            product_id=product.id,
            variable_variant_1_id=variants.variable_variant_1_id,
            variable_variant_2_id=variants.variable_variant_2_id
        )
        variables_1 = Variant.objects.filter(product__slug=slug).distinct('variable_variant_1_id')
        variables_2 = Variant.objects.filter(
            product_id=product.id,
            variable_variant_1_id=variants.variable_variant_1_id
        ).distinct('variable_variant_2_id')
    else:
        variant = Variant.objects.filter(product__slug=slug)
        variants = Variant.objects.get(id=variant[0].id)
        guarantees = Variant.objects.filter(
            product_id=product.id,
            variable_variant_1_id=variants.variable_variant_1_id,
            variable_variant_2_id=variants.variable_variant_2_id
        )
        variables_1 = Variant.objects.filter(product__slug=slug).distinct('variable_variant_1_id')
        variables_2 = Variant.objects.filter(
            product_id=product.id,
            variable_variant_1_id=variants.variable_variant_1_id
        ).distinct('variable_variant_2_id')

    is_favourite = False
    if product.favourites.filter(id=request.user.id).exists():
        is_favourite = True

    comments = Comment.objects.filter(product_id=product.id, status='approved').order_by('-id')
    comments_count = comments.count()

    context = {
        'product': product,
        'variant': variant,
        'variants': variants,
        'variables_one': variables_1,
        'guarantees': guarantees,
        'variables_two': variables_2,
        'related_products': Product.objects.get_queryset().filter(is_available=True,
                                                                  categories__products_category=product).exclude(
            id=product.id).distinct()[:6],
        'is_favourite': is_favourite,
        'comments': comments,
        'comments_count': comments_count,
    }
    return render(request, 'shop/product_detail.html', context)


class CategoryListView(ListView):
    model = Category
    template_name = 'shop/category_list.html'
    paginate_by = 24

    def get_queryset(self):
        global category, product_filter
        request = self.request
        slug = self.kwargs.get('slug')
        queryset = Product.objects.filter(categories__slug=slug, is_published=True)

        self.product_filter = ProductFilter(request.GET, queryset=queryset)

        return self.product_filter.qs

    def get_context_data(self, *args, **kwargs):
        context = super().get_context_data(*args, **kwargs)
        context['category'] = get_object_or_404(Category.objects.all_actives(), slug=self.kwargs.get('slug'))
        context['t'] = timezone.now()
        context['filter'] = self.product_filter

        params = self.request.GET.copy()
        params.pop('page', None)
        context['data'] = params.urlencode()
        return context


class BrandListView(ListView):
    model = Product
    template_name = 'shop/brand_list.html'
    paginate_by = 24

    def get_queryset(self):
        global brand
        brand = get_object_or_404(Brand, slug=self.kwargs.get('slug'))
        products = Product.objects.filter(is_published=True, brand__slug=brand.slug)
        return products

    def get_context_data(self, *args, **kwargs):
        context = super().get_context_data(*args, **kwargs)
        context['brand'] = brand
        context['t'] = timezone.now()
        return context


class ProductsListView(ListView):
    paginate_by = 24
    template_name = 'shop/products.html'

    def get_queryset(self):
        request = self.request
        queryset = Product.objects.filter(is_published=True).order_by('-id')

        self.product_filter = ProductFilter(request.GET, queryset=queryset)

        return self.product_filter.qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['filter'] = self.product_filter
        context['t'] = timezone.now()

        params = self.request.GET.copy()
        params.pop('page', None)
        context['data'] = params.urlencode()
        return context


class SearchListView(ListView):
    template_name = 'shop/search_list.html'
    paginate_by = 50

    def get_queryset(self):
        name = self.request.GET.get('q').split()
        q = functools.reduce(
            operator.or_,
            (Q(title__icontains=word) for word in name),
        )
        return Product.objects.filter(q)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search'] = self.request.GET.get('q')
        return context


class SpecialListView(ListView):
    template_name = 'shop/special_products.html'
    paginate_by = 25

    def get_queryset(self):
        return self.request.user.favourite_products.all()


@login_required
def add_comment(request, product_id):
    if request.method == 'POST':
        first_name = request.POST['first_name']
        last_name = request.POST['last_name']
        text = request.POST['text']
        rate = request.POST['rating']
        Comment.objects.create(user_id=request.user.id, product_id=product_id, first_name=first_name,
                               last_name=last_name, text=text,
                               rate=rate, created_date=timezone.now())
        messages.success(request, 'نظرت با موفقیت ثبت شد. پس از تایید منتشر میشه 🤗')
        return redirect(request.META['HTTP_REFERER'])


@login_required
def favourite_product(request, slug):
    url = request.META.get('HTTP_REFERER')
    product = get_object_or_404(Product, slug=slug)
    if request.method == 'POST':
        if request.user in product.favourites.all():
            product.favourites.remove(request.user)
            messages.warning(request, f'محصول {product.title} از لیست علاقه مندی شما حذف شد')
        else:
            product.favourites.add(request.user)
            messages.success(request, f'محصول {product.title} به لیست علاقه مندی شما اضافه شد')
        return redirect(url)


def about_us(request):
    return render(request, 'shop/about_us.html')


def contact_us(request):
    if request.method == 'POST':
        full_name = request.POST['full_name']
        text = request.POST['text']
        phone = request.POST['phone']
        Contact.objects.create(full_name=full_name, text=text, phone=phone)
        messages.success(request, 'پیغام شما ارسال شد.')
    return render(request, 'shop/contact_us.html')


def faq(request):
    return render(request, 'shop/faq.html')


def rules(request):
    return render(request, 'shop/rules.html')


def pay_methods(request):
    return render(request, 'shop/payment_methods.html')


def licenses(request):
    return render(request, 'shop/license.html')


def custom_404(request, exception):
    return render(request, 'shop/errors/404.html', status=404)


def search_results(request):
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        res = None
        game = request.GET.get('game').strip()
        qs = Product.objects.filter(Q(is_published=True),
                                    Q(title__icontains=game) | Q(en_title__icontains=game) | Q(
                                        slug__icontains=game))[:8]
        if len(qs) > 0 and len(game) > 0:
            data = []
            for position in qs:
                item = {
                    'pk': position.pk,
                    'title': position.title,
                    'slug': position.slug,
                    'image': str(position.image.url),
                }
                data.append(item)
            res = data
        else:
            res = 'محصولی پیدا نشد ...'
        return JsonResponse({'data': res})
    else:
        name = request.GET.get('q').split()

        q = functools.reduce(
            operator.or_,
            (Q(title__icontains=word) for word in name),
        )
        products = Product.objects.filter(q).order_by('-id')[:100]
        return render(request, 'shop/search_list.html', {'products': products})
