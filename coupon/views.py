from django.shortcuts import redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required

from .models import Coupon
from cart.cart import Cart

@login_required
def apply_coupon(request):
    cart = Cart(request)
    if request.method == 'POST':
        code = request.POST['coupon_code']
        request.session['coupon_code'] = code
        try:
            coupon = Coupon.objects.get(code__exact=code)
            if coupon:
                if request.user not in coupon.users.all():
                    if cart.get_total_price() >= coupon.min_order_price:
                        request.session['coupon_discount'] = int(coupon.discount_price)
                        request.session['coupon_minimum'] = int(coupon.min_order_price)
                        messages.success(request, 'کد تخفیف با موفقیت اعمال شد')
                        return redirect(request.META.get('HTTP_REFERER'))
                    else:
                        messages.warning(request,
                                         'حداقل قیمت سفارش شما باید بالای' + ' ' + str(coupon.min_order_price) + ' ' +
                                         'تومان باشد')
                        return redirect(request.META.get('HTTP_REFERER'))
                else:
                    messages.warning(request,
                                     'کد تخفیف' + ' ' + str(coupon.min_order_price) + ' ' +
                                     'استفاده شده است')
                    return redirect(request.META.get('HTTP_REFERER'))
            else:
                messages.warning(request, 'کد تخفیف' + ' ' + code + ' ' + 'نا معتبر است.')
                return redirect(request.META['HTTP_REFERER'])

        except Coupon.DoesNotExist:
            messages.warning(request, 'کد تخفیف' + ' ' + code + ' ' + 'نا معتبر است')
            return redirect(request.META.get('HTTP_REFERER'))

@login_required
def delete_coupon(request):
    if request.method == 'POST':
        if request.session['coupon_discount']:
            del request.session['coupon_discount']
            messages.success(request, 'کد تخفیف شما حذف شد')
            return redirect(request.META.get('HTTP_REFERER'))
