from celery import current_app as current_celery_app
from core.celery_config import celery_settings


def create_celery():
    celery_app = current_celery_app
    # Enter celery configurations
    celery_app.config_from_object(celery_settings, namespace="CELERY")

    # Update the confugurations here
    celery_app.conf.update(accept_content=["json", 'pickle'])
    celery_app.conf.update(task_serializer="pickle")
    celery_app.conf.update(result_serializer="pickle")
    celery_app.conf.update(worker_prefetch_multiplier=1)
    celery_app.conf.update(broker_connection_retry_on_startup=True)

    return celery_app