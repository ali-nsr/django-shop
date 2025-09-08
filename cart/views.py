from django.shortcuts import render, redirect, get_object_or_404, HttpResponse
from django.http.response import JsonResponse
from django.template.loader import render_to_string
from django.contrib import messages
from django.views.decorators.cache import never_cache
from shop.models import *
from .cart import Cart

from django.views.decorators.http import require_POST


@require_POST
def add_to_cart(request):
    variant_id = request.POST.get('variantId')
    variant = get_object_or_404(Variant, id=variant_id)
    cart = Cart(request)
    qty = int(request.POST['quantity'])
    if qty < 1:
        messages.warning(request, 'تعداد نباید کمتر از ۱ باشد')
        return redirect(request.META.get('HTTP_REFERER'))

    cart.add(variant=variant, quantity=int(qty))
    messages.success(request, variant.product.title + ' ' + 'به سبد خرید اضافه شد',extra_tags='special')
    return redirect(request.META.get('HTTP_REFERER'))

def add_to_cart_single(request, variant_id):
    variant = get_object_or_404(Variant, id=variant_id)
    cart = Cart(request)
    qty = 1
    if qty < 1:
        messages.warning(request, 'تعداد نباید کمتر از ۱ باشد')
        return redirect(request.META.get('HTTP_REFERER'))

    cart.add(variant=variant, quantity=int(qty))
    messages.success(request, variant.product.title + ' ' + 'به سبد خرید اضافه شد')
    return redirect(request.META.get('HTTP_REFERER'))

def remove_from_cart(request, variant_id):
    variant = get_object_or_404(Variant, id=variant_id)
    cart = Cart(request)
    cart.remove_all(variant=variant)
    messages.warning(request, variant.product.title + ' ' + 'از سبد خرید حذف شد')
    return redirect(request.META.get('HTTP_REFERER'))


def cart_detail(request):
    cart = Cart(request)
    total, qty, total_price_without_for_single_variant, total_price_without_discount, discount_price, discount, total_weight = 0, 0, 0, 0, 0, 0, 0

    for data in cart:
        total += float(data['variant'].total_price * data['quantity'])
        total_price_without_discount += float(data['variant'].unit_price * data['quantity'])
        discount_price = total_price_without_discount - total
        # discount += data['variant'].unit_price_discount
        qty += int(data['quantity'])
        total_price_without_for_single_variant += float(data['variant'].unit_price * data['quantity'])
        total_weight += int(data['variant'].product.weight * data['quantity'])

    context = {
        'cart': cart,
        'total_price': total + cart.calculate_tax(),
        'qty': qty,
        'total_price_without_discount': total_price_without_discount,
        'total_price_without_for_single_variant': total_price_without_for_single_variant,
        'discount_price': discount_price,
        # 'discount': discount,
        'total_weight': total_weight,
    }
    return render(request, 'cart/cart.html', context)


def increase_qty(request, variant_id):
    variant = get_object_or_404(Variant, id=variant_id)
    cart = Cart(request)
    if request.method == "POST":
        cart.increase_quantity_by_one(variant)
        messages.success(request, 'تعداد افزایش یافت')
        return redirect(request.META.get('HTTP_REFERER'))


def decrease_qty(request, variant_id):
    variant = get_object_or_404(Variant, id=variant_id)
    cart = Cart(request)
    if request.method == "POST":
        cart.decrease_quantity_by_one(variant)
        messages.warning(request, 'تعداد کاهش یافت')

        if request.session.get('coupon_discount'):
            if cart.get_total_price() < request.session['coupon_minimum']:
                del request.session['coupon_discount']
                del request.session['coupon_minimum']

        return redirect(request.META.get('HTTP_REFERER'))
