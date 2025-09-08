from django.contrib import admin
from django.urls import path, include
from django.conf import settings as conf_settings
from django.contrib.sitemaps.views import sitemap
from django.views.generic import TemplateView

from services.sitemaps import *

sitemaps = {
    'product': ProductViewSitemap,
    'brands': BrandViewSitemap,
    'categories': CategoryViewSitemap,
    'article': ArticleViewSitemap,
    'static_pages': StaticViewSitemap,
}

urlpatterns = [
    path('', include('shop.urls', namespace='shop')),
    path('', include('pwa.urls')),
    path('cart/', include('cart.urls', namespace='cart')),
    # path('compare/', include('compare.urls', namespace='compare')),
    path('order/', include('order.urls', namespace='order')),
    path('coupon/', include('coupon.urls', namespace='coupon')),
    path('payment/', include('payment.urls', namespace='payment')),
    path('account/', include('accounts.urls', namespace='accounts')),
    path('blog/', include('blog.urls', namespace='blog')),
    path('robots.txt', TemplateView.as_view(template_name="services/robots.txt", content_type='text/plain')),

    path('admin/', admin.site.urls),
    path('chaining/', include('smart_selects.urls')),
    path('ckeditor/', include('ckeditor_uploader.urls')),

]

if conf_settings.DEBUG:
    from django.conf.urls.static import static
    from debug_toolbar.toolbar import debug_toolbar_urls

    urlpatterns += static(conf_settings.STATIC_URL, document_root=conf_settings.STATIC_ROOT)
    urlpatterns += static(conf_settings.MEDIA_URL, document_root=conf_settings.MEDIA_ROOT)
    urlpatterns += debug_toolbar_urls()
# else:
#     handler404 = 'shop.views.custom_404'
#     handler500 = 'shop.views.custom_500'


urlpatterns += path('sitemap.xml', sitemap, {
    'sitemaps': sitemaps, 'template_name': 'services/sitemap.xml',
}, name='sitemap'),
