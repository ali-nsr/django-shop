from django.conf import settings
from celery import shared_task

from ippanel import Client

sms = Client(settings.IPPANEL_API_KEY)


@shared_task(queue='celery', autoretry_for=(Exception,), max_retries=3, retry_backoff=True)
def send_verification_phone_sms_async(verify_code, user_phone):
    pattern_values = {
        "code": f"{verify_code}",
    }
    sms.send_pattern(
        "pattern code",
        f"sender number",
        f"{user_phone}",
        pattern_values,
    )
