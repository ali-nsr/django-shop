from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.translation import gettext_lazy as _
from datetime import timedelta
from random import randint
from shipping.models import Province, City, WeightPrice
from .models import Order, ItemOrder
from coupon.models import Coupon


def calculate_shipping_price(order_weight):
    # total_weight_price(order, total_weight)
    weight_price = WeightPrice.objects.last()
    if order_weight <= 500:
        return int(weight_price.price_0_to_half)
    elif order_weight > 500 and order_weight <= 1000:
        return int(weight_price.price_half_to_1)
    elif order_weight > 1000 and order_weight <= 2000:
        return int(weight_price.price_1_to_2)
    elif order_weight > 2000 and order_weight <= 3000:
        return int(weight_price.price_2_to_3)
    elif order_weight > 3000 and order_weight <= 4000:
        return int(weight_price.price_3_to_4)
    elif order_weight > 4000 and order_weight <= 5000:
        return int(weight_price.price_4_to_5)
    elif order_weight > 5000 and order_weight <= 6000:
        return int(weight_price.price_5_to_6)
    elif order_weight > 6000 and order_weight <= 7000:
        return int(weight_price.price_6_to_7)
    elif order_weight > 7000 and order_weight <= 8000:
        return int(weight_price.price_7_to_8)
    elif order_weight > 8000 and order_weight <= 9000:
        return int(weight_price.price_8_to_9)
    elif order_weight > 9000 and order_weight <= 10000:
        return int(weight_price.price_9_to_10)
    elif order_weight > 10000 and order_weight <= 11000:
        return int(weight_price.price_10_to_11)
    elif order_weight > 11000 and order_weight <= 12000:
        return int(weight_price.price_11_to_12)
    elif order_weight > 12000 and order_weight <= 13000:
        return int(weight_price.price_12_to_13)
    elif order_weight > 13000 and order_weight <= 14000:
        return int(weight_price.price_13_to_14)
    elif order_weight > 14000 and order_weight <= 15000:
        return int(weight_price.price_14_to_15)
    elif order_weight > 15000 and order_weight <= 16000:
        return int(weight_price.price_15_to_16)
    elif order_weight > 16000 and order_weight <= 17000:
        return int(weight_price.price_16_to_17)
    elif order_weight > 17000 and order_weight <= 18000:
        return int(weight_price.price_17_to_18)
    elif order_weight > 18000 and order_weight <= 19000:
        return int(weight_price.price_18_to_19)
    elif order_weight > 19000 and order_weight <= 20000:
        return int(weight_price.price_19_to_20)
    elif order_weight > 20000 and order_weight <= 21000:
        return int(weight_price.price_20_to_21)
    elif order_weight > 21000 and order_weight <= 22000:
        return int(weight_price.price_21_to_22)
    elif order_weight > 22000 and order_weight <= 23000:
        return int(weight_price.price_22_to_23)
    elif order_weight > 23000 and order_weight <= 24000:
        return int(weight_price.price_23_to_24)
    elif order_weight > 24000 and order_weight <= 25000:
        return int(weight_price.price_24_to_25)
    elif order_weight > 25000 and order_weight <= 26000:
        return int(weight_price.price_25_to_26)
    elif order_weight > 26000 and order_weight <= 27000:
        return int(weight_price.price_26_to_27)
    elif order_weight > 27000 and order_weight <= 28000:
        return int(weight_price.price_27_to_28)
    elif order_weight > 28000 and order_weight <= 29000:
        return int(weight_price.price_28_to_29)
    elif order_weight > 29000 and order_weight <= 30000:
        return int(weight_price.price_29_to_30)
    elif order_weight > 30000:
        return int(weight_price.price_30_to_higher)


@login_required
def checkout(request):
    from cart.cart import Cart

    cart = Cart(request)
    total, qty, total_price_without_for_single_variant, total_price_without_discount, discount_price, discount, total_weight = 0, 0, 0, 0, 0, 0, 0

    for data in cart:
        total += int(data['variant'].total_price * data['quantity'])
        total_price_without_discount += int(data['variant'].unit_price * data['quantity'])
        discount_price = total_price_without_discount - total
        # discount += data['variant'].unit_price_discount
        qty += int(data['quantity'])
        total_price_without_for_single_variant += int(data['variant'].unit_price * data['quantity'])
        total_weight += int(data['variant'].product.weight * data['quantity'])

    context = {
        'cart': cart,
        'total_price': total + cart.calculate_tax(),
        'qty': qty,
        'total_price_without_discount': total_price_without_discount,
        'total_price_without_for_single_variant': total_price_without_for_single_variant,
        'discount_price': discount_price,
        'total_weight': total_weight,
        'provinces': Province.objects.all(),
    }
    return render(request, 'order/checkout.html', context)


def create_order(request):
    from cart.cart import Cart

    cart = Cart(request)
    if request.user.is_authenticated and request.user.is_verified:
        if request.method == 'POST':
            if cart:
                total_weight = 0
                for data in cart:
                    total_weight += int(data['variant'].product.weight * data['quantity'])

                shipping_price = calculate_shipping_price(total_weight)

                order = Order.objects.create(
                    user_id=request.user.id,
                    province_id=request.POST['province'],
                    city_id=request.POST['city'],
                    address=request.POST['address'],
                    phone=request.POST['phone'],
                    first_name=request.POST['first_name'],
                    last_name=request.POST['last_name'],
                    post_code=request.POST['post_code'],
                    weight=total_weight,
                    shipping_price=shipping_price,
                    tax_price=cart.calculate_tax(),
                    status='not_paid',
                    latitude=request.POST['clk_lat1'] if request.POST['clk_lat1'] else 0.0,
                    longitude=request.POST['clk_lng1'] if request.POST['clk_lng1'] else 0.0,
                    order_code=f'CS-{randint(1111111111, 9999999999)}'
                )
                order.expire_date = order.created_date + timedelta(hours=8)
                order.save(update_fields=['expire_date'])

                for item in cart:
                    ItemOrder.objects.create(user_id=request.user.id,
                                             order_id=order.id,
                                             variant=item['variant'],
                                             price=item['variant'].total_price,
                                             variable_type_1=item['variant'].variable_type_1,
                                             variable_1=item['variant'].variable_variant_1,
                                             variable_type_2=item['variant'].variable_type_2,
                                             variable_2=item['variant'].variable_variant_2,
                                             guarantee_variant=item['variant'].guarantee_variant,
                                             unit_price=item['variant'].unit_price,
                                             discount=item['variant'].discount,
                                             quantity=item['quantity'])

                if request.session.get('coupon_discount'):
                    order.coupon = request.session['coupon_discount']
                    order.save()
                    coupon = Coupon.objects.get(code__exact=request.session['coupon_code'])
                    coupon.users.add(request.user)
                    coupon.save()
                    del request.session['coupon_discount']
                    del request.session['coupon_minimum']
                    del request.session['coupon_code']

                cart.clear()
                messages.success(request, 'سفارش شما با موفقیت ثبت شد. لطفا سفارش خود را پرداخت کنید')
                return redirect('accounts:order-detail', order.id)
            else:
                messages.warning(request, _('ثبت خرید شما خالی است'))
                return redirect('/')
    else:
        messages.warning(request, _('ابتدا ورود یا ثبت نام کنید'))
        return redirect('/')


def order_complete(request):
    order = Order.objects.filter(user_id=request.user.id, is_paid=False).first()
    context = {
        'order': order,
    }
    return render(request, 'order/order_complete.html', context)


def load_cities(request):
    province_id = request.GET.get('province_id')
    cities = City.objects.filter(province_id=province_id)
    return render(request, 'order/cities_list_options.html', {'cities': cities})
