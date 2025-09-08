from django.conf import settings
from celery import shared_task

from ippanel import Client

sms = Client(settings.IPPANEL_API_KEY)


@shared_task(queue='celery', autoretry_for=(Exception,), max_retries=3, retry_backoff=True)
def order_is_paid_sms_async(order_code, user_phone):
    pattern_values = {
        "ordernumber": f"{order_code}",
    }
    sms.send_pattern(
        "pattern code",
        f"sender number",
        f"{user_phone}",
        pattern_values,
    )
