# producer/tasks.py
import asyncio
import os
import sys
import orjson
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
from aiokafka import AIOKafkaProducer
from celery import  shared_task

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.session import get_sync_session
from producer.celery_app import celery_app
from datetime import datetime
from common.config import env
from models.transaction_models import SYSMessageQueue
KAFKA_BROKERS ="redpanda:9092"
# Add topic mapping constants
CHANNEL_TOPICS = {
    "Email": "msg.dispatch.requested.email",
    "WhatsApp": "msg.dispatch.requested.whatsapp", 
    "SMS": "msg.dispatch.requested.sms",
    "Telegram": "msg.dispatch.requested.telegram",
    "Slack": "msg.dispatch.requested.slack",
    "Push Notification": "msg.dispatch.requested.push",
    "Inapp": "msg.dispatch.requested.inapp",
    "Voice": "msg.dispatch.requested.voice",
    "Webhook": "msg.dispatch.requested.webhook",
}

async def push_to_kafka(messages):
    """Push batched messages to Redpanda asynchronously, routing by channel"""
    producer = AIOKafkaProducer(
        bootstrap_servers=KAFKA_BROKERS,
        value_serializer=lambda v: orjson.dumps(v)
    )
    await producer.start()
    try:
        for msg in messages:
            # Get channel and determine topic
            channel = getattr(msg, "Channel", "Email")  # Default to Email if not set
            topic = CHANNEL_TOPICS.get(channel, CHANNEL_TOPICS["Email"])
            
            try:
                payload_body = orjson.loads(msg.Payload) if isinstance(msg.Payload, (bytes, str)) else msg.Payload
            except Exception:
                payload_body = msg.Payload
                
            payload = {
                "recid": getattr(msg, "RecId", None),
                "message_id": getattr(msg, "MessageId", None),
                "channel": getattr(msg, "Channel"),
                "provider": getattr(msg, "Provider"),
                "payload": payload_body,
                "organization_id": getattr(msg, "OrganizationId")
            }
            await producer.send_and_wait(topic, payload)
            print(f"Pushed message {msg.MessageId} to topic {topic} for channel {channel} and organization {msg.OrganizationId}")
    finally:
        await producer.stop()


# @celery_app.task(name="dispatch_email_tasks")

@shared_task
def dispatch_email_tasks():
    """Fetch queued messages from DB and push to appropriate Redpanda topics"""
    print("Dispatching messages...")
    session = get_sync_session()
    try:
        messages = (
            session.query(SYSMessageQueue)
            .filter_by(Status="In-Queue", TransactionType="Campaign")
            .limit(100)
            .all()
        )

        if not messages:
            print("No messages found in queue.")
            return

        # mark picked messages as In-Progress
        for msg in messages:
            msg.Status = "In-Progress"
            msg.ModifiedDatetime = datetime.utcnow()
        session.commit()

        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(push_to_kafka(messages))

        # After successful push mark as QUEUED
        for msg in messages:
            msg.Status = "QUEUED"
            msg.ModifiedDatetime = datetime.utcnow()
        session.commit()

        print(f"Pushed {len(messages)} messages to Redpanda topics.")

    except Exception as e:
        session.rollback()
        print(f"Error while dispatching messages: {e}")
    finally:
        session.close()