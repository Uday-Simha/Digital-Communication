# #producer/celery_app.py
import os
import sys
from datetime import timedelta
from celery import Celery
from celery.schedules import crontab
# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from common.config import env

celery_app = Celery(
    "producer",
    broker="redis://localhost:6379/0",
    backend="redis://localhost:6379/2" 
)

# Auto-discover tasks inside the producer package
celery_app.autodiscover_tasks(["producer.tasks"])

celery_app.conf.beat_schedule = {
    "dispatch-email-every-minute": {
        "task": "producer.tasks.dispatch_email_tasks",
        "schedule": timedelta(minutes=1),
    },

}


celery_app.conf.timezone = "Asia/Kolkata"


    # 'flush-daily-quotas': {
    #         'task': 'messageengine.consumer.flush_scheduler.flush_daily_quotas',
    #         'schedule': crontab(hour=0, minute=0),  # Midnight daily
    #     },
    #     'finalize-daily-periods': {
    #         'task': 'messageengine.consumer.flush_scheduler.finalize_daily_periods',
    #         'schedule': crontab(hour=23, minute=59),  # 23:59 daily
    #     },
    #     'flush-monthly-quotas': {
    #         'task': 'messageengine.consumer.flush_scheduler.flush_monthly_quotas',
    #         'schedule': crontab(day_of_month=1, hour=0, minute=1),  # 1st of month at 00:01
    #     },