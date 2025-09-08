from celery import shared_task
from config.celery import app
from django.utils import timezone
from celery.schedules import crontab

from .models import Order


@shared_task(queue='celery', autoretry_for=(Exception,), max_retries=3, retry_backoff=True)
def delete_old_orders():
    old_orders = Order.objects.filter(is_paid=False, expire_date__lt=timezone.now())
    for order in old_orders:
        order.delete()


app.conf.beat_schedule = {
    'Delete Old Orders': {
        'task': 'order.tasks.delete_old_orders',
        'schedule': crontab(hour='*/8'),
    },
}
