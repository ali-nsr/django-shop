from django.shortcuts import get_object_or_404
from celery import shared_task

from .models import Article, ArticleViews


@shared_task(queue='celery:1', autoretry_for=(Exception,), max_retries=3, retry_backoff=True)
def calculate_article_views_async(ip, user_agent, slug):
    article = get_object_or_404(Article, slug=slug)
    views = ArticleViews.objects.filter(ip=ip, user_agent__exact=user_agent, article_id=article.id)

    if not views.exists():
        ArticleViews.objects.create(ip=ip, user_agent=user_agent, article_id=article.id)
        article.views_count += 1
        article.save()
