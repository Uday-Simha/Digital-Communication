from core.celery_utils import create_celery

# Create a celery instance
celery = create_celery()

# Enter the tasks here
@celery.task(name="dummy_addition", bind=True, max_retries=3, queue="add_nums_queue")
def add_numbers(self, x:int, y:int):
    summation = x + y
    return summation
 