from django.shortcuts import redirect, HttpResponse
from django.conf import settings as conf_settings
from django.contrib.auth.decorators import login_required
from order.models import Order
import requests, json
from django.contrib import messages

from .tasks import order_is_paid_sms_async

MERCHANT = conf_settings.ZARINPAL_MERCHANT

ZP_API_REQUEST = "https://api.zarinpal.com/pg/v4/payment/request.json"
ZP_API_VERIFY = "https://api.zarinpal.com/pg/v4/payment/verify.json"
ZP_API_STARTPAY = "https://www.zarinpal.com/pg/StartPay/{authority}"
description = "description"  # Required
email = ''  # Optional
mobile = ''  # Optional
CallbackURL = 'http://127.0.0.1:8000/payment/verify/'

amount = 0
orderID = 0


@login_required
def send_request(request, order_id, order_price):
    global amount
    global orderID
    amount = order_price * 10
    orderID = order_id
    req_data = {
        "merchant_id": MERCHANT,
        "amount": amount,
        "callback_url": CallbackURL,
        "description": description,
    }
    req_header = {"accept": "application/json",
                  "content-type": "application/json'"}
    req = requests.post(url=ZP_API_REQUEST, data=json.dumps(
        req_data), headers=req_header)
    authority = req.json()['data']['authority']
    if len(req.json()['errors']) == 0:
        return redirect(ZP_API_STARTPAY.format(authority=authority))
    else:
        e_code = req.json()['errors']['code']
        e_message = req.json()['errors']['message']
        return HttpResponse(f"Error code: {e_code}, Error Message: {e_message}")


@login_required
def verify(request):
    last_order = Order.objects.filter(user_id=request.user.id).last()
    t_status = request.GET.get('Status')
    t_authority = request.GET['Authority']
    if request.GET.get('Status') == 'OK':
        req_header = {"accept": "application/json",
                      "content-type": "application/json'"}
        req_data = {
            "merchant_id": MERCHANT,
            "amount": last_order.total * 10,
            "authority": t_authority
        }
        req = requests.post(url=ZP_API_VERIFY, data=json.dumps(req_data), headers=req_header)
        if len(req.json()['errors']) == 0:
            t_status = req.json()['data']['code']
            if t_status == 100:
                paid_order = Order.objects.filter(user_id=request.user.id).last()
                paid_order.status = 'pending'
                paid_order.is_paid = True
                paid_order.save()
                for item in paid_order.item_orders.all():
                    item.variant.product.sells += 1
                    item.variant.amount -= 1
                    item.variant.product.save()
                    item.variant.save()

                order_is_paid_sms_async(paid_order.order_code, paid_order.user.phone)

                messages.success(request, 'خرید شما با موفقیت انجام شد. با تشکر از اعتماد شما')
                return redirect('accounts:order-detail', paid_order.id)
            elif t_status == 101:
                messages.warning(request, 'خطایی رخ داد.')
                return redirect('shop:index')
            else:
                messages.warning(request, 'خطایی رخ داد.')
                return redirect('accounts:order-detail', last_order.id)
        else:
            e_code = req.json()['errors']['code']
            e_message = req.json()['errors']['message']
            return HttpResponse(f"Error code: {e_code}, Error Message: {e_message}")
    else:
        messages.warning(request, 'پرداخت موفقیت آمیز نبود یا کنسل شد! لطفا دوباره امتحان کنید.')
        return redirect('shop:index')
