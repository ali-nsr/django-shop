from django.shortcuts import render, get_object_or_404
from django.views.generic import ListView
from django.db.models import Q

from bs4 import BeautifulSoup

import operator
import functools

from services.decorators import has_admin_access
from .models import Article, Category
from .tasks import calculate_article_views_async

def index(request):
    latest_articles = Article.objects.filter(is_active=True).order_by('-created_date')[:12]
    most_visited = Article.objects.get_active_articles().order_by('views_count')[:6]
    special_articles = Article.objects.get_special_articles()
    special_article_1 = special_articles.first()
    special_article_others = special_articles[1:]
    context = {
        'latest_articles': latest_articles,
        'most_visited': most_visited,
        'special_article_1': special_article_1,
        'special_article_others': special_article_others,
    }
    return render(request, 'blog/index.html', context)

def article_detail(request, slug):
    article = get_object_or_404(Article, slug=slug, is_active=True)
    latest_articles = Article.objects.filter(is_active=True).order_by('-created_date')[:5]

    # get h tags with content

    # scraping article
    soup = BeautifulSoup(article.content, 'lxml')
    # creating a list of all common heading tags
    heading_tags = ['h2', 'h3', 'h4', 'h5', 'h6']
    htags = []

    for tags in soup.find_all(heading_tags):
        htags.append(tags.text.strip())

    # add views
    remote_addr = request.META.get('REMOTE_ADDR')
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = remote_addr
    user_agent = request.headers.get('User-Agent')
    calculate_article_views_async(ip, user_agent, slug)

    context = {
        'article': article,
        'latest_articles': latest_articles,
        'related_articles': Article.objects.filter(is_active=True, categories__article=article).exclude(
            id=article.id).distinct()[:4],
        'htags': htags,
    }
    return render(request, 'blog/article_detail.html', context)


class CategoryListView(ListView):
    model = Category
    template_name = 'blog/category_list.html'
    paginate_by = 10

    def get_queryset(self):
        slug = self.kwargs.get('slug')
        category = get_object_or_404(Category, slug=slug, is_active=True)
        return Article.objects.filter(categories__slug=category.slug, is_active=True)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['category'] = get_object_or_404(Category, slug=self.kwargs.get('slug'))
        context['latest_articles'] = Article.objects.filter(is_active=True).order_by('-created_date')[:5]
        return context


class ArticleSearchView(ListView):
    model = Article
    template_name = 'blog/search_list.html'
    paginate_by = 10

    def get_queryset(self):
        name = self.request.GET.get('q').split()
        q = functools.reduce(
            operator.or_,
            (Q(title__icontains=word) for word in name),
        )
        return self.model.objects.filter(q)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search'] = self.request.GET.get('q')
        context['latest_articles'] = Article.objects.filter(is_active=True).order_by('-created_date')[:5]
        return context
