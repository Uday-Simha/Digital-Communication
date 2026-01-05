import os
from functools import lru_cache
from kombu import Queue
from core.conf import settings


class BaseConfig:
    """Celery Configuration"""

    broker_url = "amqp://guest:guest@localhost:5672//"

    # using rpc backend
    result_backend = 'rpc://'
    #using postgres backend
    # result_backend = 'db+postgresql://postgres:kaima2182@localhost/celery'
    # broker_transport = 'amqp'
    # result_backend = f'postgresql://{settings.DB_USER}:{settings.DB_PASSWORD}@{settings.DB_HOST}:'
    # f'{settings.DB_PORT}/{settings.DB_DATABASE}'
    result_backend = 'db+postgresql://postgres:Stay%40340@192.168.11.51/DigiXpenseAPI-Final5'
    task_default_queue = 'default'

    task_queues = (

        # default queue
        Queue('celery'),

        # custom queues
        Queue("add_nums_queue"),
        Queue("multiply_numbers_queue"),
    )

    # Specify the number of concurrencies 
    # worker_concurrency = 1

    # The folder with celery tasks
    include: list = ['celery_tasks']



# @lru_cache()
def GetSettings():
    return BaseConfig()

celery_settings = GetSettings()