from django.urls import path

from . import views

app_name = 'order'

urlpatterns = [
    path('checkout/', views.checkout, name='checkout'),
    path('order-create/', views.create_order, name='create_order'),
    path('order-complete/', views.order_complete, name='order-complete'),
    path('ajax/load-cities/', views.load_cities, name='load_cities'),  # ajax load cities
]
