from django.urls import path
from . import views

app_name = 'payment'

urlpatterns = [
    path('send-request/<int:order_id>/<int:order_price>/', views.send_request,
         name='send-request'),
    path('verify/', views.verify, name='verify'),
]
