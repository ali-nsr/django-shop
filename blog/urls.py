from django.urls import path

from . import views

app_name = 'blog'

urlpatterns = [
    path('', views.index, name='index'),
    path('<slug>/', views.article_detail, name='article-detail'),
    path('category/<slug>/', views.CategoryListView.as_view(), name='category-list'),
    path('search/qs/', views.ArticleSearchView.as_view(), name='search-list'),
]