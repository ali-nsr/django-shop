from django.urls import path, include

from . import views

app_name = 'shop'

urlpatterns = [
    path('', views.index, name='index'),
    path('products/', views.ProductsListView.as_view(), name='products'),
    path('product/<slug>/', views.detail, name='product-detail'),
    path('category/<slug>/', views.CategoryListView.as_view(), name='category-list'),
    path('brand/<slug>/', views.BrandListView.as_view(), name='brand-list'),
    path('special-producus/', views.SpecialListView.as_view(), name='special-products-list'),
    path('search/', views.SearchListView.as_view(), name='search-list'),
    path('products/search/', views.search_results, name='search'),
    path('comment/add/<product_id>/', views.add_comment, name='add-comment'),
    path('favourite/<slug>/', views.favourite_product, name='favourite-product'),
]

# static pages
static_pages_urlpatterns = [
    path('about-us/', views.about_us, name='about-us'),
    path('contact-us/', views.contact_us, name='contact-us'),
    path('faq/', views.faq, name='faq'),
    path('rules/', views.rules, name='rules'),
    path('pay-methods/', views.pay_methods, name='pay-methods'),
    path('licenses/', views.licenses, name='licenses'),
]

urlpatterns += static_pages_urlpatterns
