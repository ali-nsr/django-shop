from django.urls import path
from . import views

app_name = 'cart'
urlpatterns = [
    path('', views.cart_detail, name='cart-detail'),
    path('add-to-cart/', views.add_to_cart, name='add-to-cart'),
    path('add-to-cart-single/<variant_id>/', views.add_to_cart_single, name='add-to-cart-single'),
    path('remove-from-cart/<variant_id>/', views.remove_from_cart, name='remove-from-cart'),
    path('increase/<variant_id>/', views.increase_qty, name='increase-qty'),
    path('decrease/<variant_id>/', views.decrease_qty, name='decrease-qty'),
]
