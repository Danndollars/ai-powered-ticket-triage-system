import os
from celery import Celery

REDIS_HOST = os.getenv("REDIS_HOST", "redis")
REDIS_PORT = os.getenv("REDIS_PORT", 6379)

REDIS_URL = f"redis://{REDIS_HOST}:{REDIS_PORT}/0"

celery = Celery("ticket_system", broker=REDIS_URL, backend=REDIS_URL)

celery.conf.update( task_serializer = "json", 
                    result_serializer = "json",
                    accept_content = ["json"]
                    )

celery.conf.imports = ("app.tasks.ticket_tasks",)