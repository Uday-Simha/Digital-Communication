from core.celery_utils import create_celery

# Create a celery instance
celery = create_celery()

# Enter the tasks here
@celery.task(name="dummy_multiplication", bind=True, max_retries=3, queue="multiply_numbers_queue")
def multiply_numbers(self, x:int, y:int):
    prod = x * y
    return prod
 