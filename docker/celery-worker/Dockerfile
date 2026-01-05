FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY messageengine/producer/ ./producer/
COPY . .
CMD ["celery", "-A", "messageengine.producer.celery_app", "worker", "--loglevel=info"]
