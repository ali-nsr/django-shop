from .models import Category, Article


def categories(request):
    blog_categories=Category.objects.get_active_categories().select_related('parent')
    return {
        'blog_categories': blog_categories,
        'blog_categories_footer_1': blog_categories[0:6],
        'blog_categories_footer_2': blog_categories[6:12],
        'last_month_most_visited': Article.objects.month_most_visited(),
        'latest_articles_footer': Article.objects.get_latest_articles(),
    }
