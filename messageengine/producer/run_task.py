# producer/run_task.py
from producer.tasks import dispatch_email_tasks

dispatch_email_tasks.delay()
