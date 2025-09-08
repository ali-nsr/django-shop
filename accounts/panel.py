from django.contrib.messages.views import SuccessMessageMixin
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth import logout
from django.views.generic import UpdateView
from django.utils import timezone

from order.models import Order, User
from coupon.models import Coupon


def dashboard(request):
    orders = Order.objects.filter(user_id=request.user.id)
    context = {
        'orders': orders,
    }
    return render(request, 'accounts/panel/dashboard.html', context)


def orders(request):
    orders = Order.objects.filter(user_id=request.user.id)
    context = {
        'orders': orders
    }
    return render(request, 'accounts/panel/orders.html', context)


def order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    context = {
        'order': order
    }
    return render(request, 'accounts/panel/order_detail.html', context)


def coupon_list(request):
    coupons = Coupon.objects.all()
    now = timezone.now()
    return render(request, 'accounts/panel/coupons.html', {'coupons': coupons, 'now': now})


def order_delete(request, order_id):
    if request.method == 'POST':
        order = get_object_or_404(Order, id=order_id)
        order.delete()
        messages.success(request, 'سفارش حذف شد')
        return redirect(request.META['HTTP_REFERER'])


def favourites(request):
    context = {
        'products': request.user.favourite_products.all,
    }
    return render(request, 'accounts/panel/favourites.html', context)


def setting(request):
    return render(request, 'accounts/panel/settings.html')


class UpdateInfoView(SuccessMessageMixin, UpdateView):
    from django.urls import reverse_lazy
    model = User
    fields = ['first_name', 'last_name', 'email']
    success_url = reverse_lazy('accounts:setting')
    success_message = 'بروز رسانی با موفقیت انجام شد'
    template_name = 'accounts/panel/settings.html'

    def get_object(self, queryset=None):
        return User.objects.get(pk=self.request.user.pk)


def change_password(request):
    if request.method == 'POST':
        current_password = request.POST['current_password']
        new_password = request.POST['new_password']
        confirm_password = request.POST['confirm_password']
        user = get_object_or_404(User, id=request.user.id)
        if user.check_password(current_password):
            if new_password == confirm_password:
                user.set_password(new_password)
                user.save()
                logout(request)
                messages.success(request, 'رمز عبور جدید ثبت شد. با رمز جدید وارد شو')
                return redirect('accounts:login')
            else:
                messages.warning(request, 'رمز عبور جدید با تایید رمز عبور جدید برابر نیست')
                return redirect(request.META['HTTP_REFERER'])
        else:
            messages.warning(request, 'رمز عبور فعلی اشتباهه')
            return redirect(request.META['HTTP_REFERER'])
