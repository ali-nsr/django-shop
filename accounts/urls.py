from django.urls import path

from . import views
from . import panel

app_name = 'accounts'

urlpatterns = [
    # authenticate
    path('register/', views.RegisterView.as_view(), name='register'),
    path('register/verify-phone/', views.VerifyPhone.as_view(), name='verify-phone'),
    path('register/resend-code/', views.VerifyResendCode.as_view(), name='verify-resend-code'),
    path('login/', views.LoginView.as_view(), name='login'),
    path('logout/', views.LogoutView.as_view(), name='logout'),
    path('forgot-password/', views.forgot_password, name='forgot-password'),
    path('reset-password/<user_temp_code>/', views.reset_password, name='reset-password'),
    # change password
    # path('change-password/', views.ChangePasswordView.as_view(), name='change-password'),
]

panel_urlpatterns = [
    path('panel/dashboard/', panel.dashboard, name='dashboard'),
    path('panel/setting/', panel.setting, name='setting'),
    path('panel/setting/update-info/', panel.UpdateInfoView.as_view(), name='update-info'),
    path('panel/setting/change-pasword/', panel.change_password, name='change-password'),
    path('panel/orders/', panel.orders, name='orders'),
    path('panel/orders/<order_id>/', panel.order_detail, name='order-detail'),
    path('panel/favourites/', panel.favourites, name='favourites'),
    path('panel/coupons/', panel.coupon_list, name='coupons'),
    path('panel/orders/delete/<order_id>/', panel.order_delete, name='order-delete'),
]

urlpatterns += panel_urlpatterns
