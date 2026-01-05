# consumer/webhook_consumer.py
import asyncio
import orjson
import os
from aiokafka import AIOKafkaConsumer, AIOKafkaProducer
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import select
from models.transaction_models import SYSMessageLogs
from datetime import datetime, timezone
import logging
import warnings
from sqlalchemy.exc import SAWarning
import httpx
from common.config import env

logging.basicConfig(level=logging.INFO)
for noisy in ["hpack", "h2", "httpx", "urllib3", "msal", "passlib", "authority"]:
    logging.getLogger(noisy).setLevel(logging.WARNING)
warnings.filterwarnings("ignore", category=SAWarning)

# Kafka & DB settings
KAFKA_BOOTSTRAP = os.environ.get("KAFKA_BOOTSTRAP", "redpanda:9092")
WEBHOOK_TOPIC = os.environ.get("WEBHOOK_TOPIC", "msg.webhook.email.events")
DLQ_TOPIC = os.environ.get("WEBHOOK_DLQ_TOPIC", "dlq.webhook.email.events")
GROUP_ID = os.environ.get("WEBHOOK_GROUP", "webhook-event-consumers")

# DATABASE_URL_ASYNC = os.environ.get(
#     "DATABASE_URL_ASYNC",
#     "postgresql+asyncpg://postgres:root@192.168.11.110:5432/DigiNotifications"
# )
DATABASE_URL_ASYNC = env("MESSAGE_ASYNC_DATABASE_URL")

CALLBACK_URL= os.environ.get(
    "BREVO_CALLBACK_URL",
    "https://api.digidelight.io/api/v1/master/catalogdata/webhook/webhook/"
)

engine = create_async_engine(DATABASE_URL_ASYNC, future=True, echo=False)
AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

EVENT_STATUS_MAP = {
    'request': 'Sent',
    'delivered': 'Delivered',
    'opened': 'Opened',
    'unique_opened': 'First Opened',
    'click': 'Clicked',
    'soft_bounce': 'Soft Bounce',
    'hard_bounce': 'Hard Bounce',
    'invalid_email': 'Invalid Email',
    'deferred': 'Deferred',
    'complaint': 'Complaint',
    'unsubscribed': 'Unsubscribed',
    'blocked': 'Blocked',
    'error': 'Error',
}

async def process_message(msg_obj: dict, db: AsyncSession, producer: AIOKafkaProducer):
    """
    Process and enrich Kafka message before persisting.
    """
    try:
        print(f"[Consumer] Processing message_id={msg_obj.get('message_id')}")

        org_id = msg_obj.get("organization_id")
        message_id = msg_obj.get("message_id")
        event = (msg_obj.get("event") or "").lower()
        status = msg_obj.get("mapped_status", "Unknown")
        raw_payload = msg_obj.get("raw_payload", {})

        if not message_id:
            print("[Consumer] Skipping message with no message_id")
            return False

        #  Enrichment step (fetch campaign/channel/event type)
        result = await db.execute(
            select(SYSMessageLogs).where(SYSMessageLogs.MessageId == message_id).limit(1)
        )
        existing_log = result.scalars().first()
        print(f"[Consumer] Enrichment fetched existing log: {existing_log is not None}")
        if existing_log:

            Transaction_id = getattr(existing_log, "TransactionId", None) if existing_log else None
            channel = getattr(existing_log, "Channel", None) if existing_log else None
            Transaction_type = getattr(existing_log, "TransactionType", "Campaign") if existing_log else 'Campaign'

            #  Insert new webhook event record
            new_log = SYSMessageLogs(
                MessageId=message_id,
                Status=status,
                Channel=channel,
                CampaignId=Transaction_id,
                OrganizationId=org_id,
                EventType=Transaction_type,
            )

            db.add(new_log)
            await db.commit()

            print(f"[Consumer]  Stored event '{event}' for MessageId={message_id}")
            callback_response = None
            # try:
            print(f"[Callback] Preparing to forward to {CALLBACK_URL} for org={org_id}, msg_id={message_id}")
            async with httpx.AsyncClient(timeout=10.0) as client:
                callback_payload = {
                    "organization_id": org_id,
                    "payload": raw_payload
                }
                print(f"[Callback] Forwarding to {CALLBACK_URL} for org={org_id}, msg_id={message_id}")
                print(f"[Callback] Payload: {callback_payload}")

                callback_response = await client.post(CALLBACK_URL, json=callback_payload)
                print(f"[Callback] Forwarded to {CALLBACK_URL}, status={callback_response.status_code}")

                if callback_response.status_code >= 400:
                    print(f"[Callback]  Error: {callback_response.text}")
            return True

    except Exception as exc:
        print(f"[Consumer]  Error processing message {msg_obj.get('message_id')}: {exc}")
        await db.rollback()
        # send to DLQ
        try:
            await producer.send_and_wait(DLQ_TOPIC, {
                "original": msg_obj,
                "error": str(exc),
                "ts": datetime.now(timezone.utc).isoformat()
            })
        except Exception as dlq_exc:
            print(f"[Consumer]  Failed to send to DLQ: {dlq_exc}")
        return False


async def main():
    consumer = AIOKafkaConsumer(
        WEBHOOK_TOPIC,
        bootstrap_servers=KAFKA_BOOTSTRAP,
        group_id=GROUP_ID,
        value_deserializer=lambda v: orjson.loads(v),
    )
    producer = AIOKafkaProducer(
        bootstrap_servers=KAFKA_BOOTSTRAP,
        value_serializer=lambda v: orjson.dumps(v),
    )

    await consumer.start()
    await producer.start()
    print(f"[Consumer] Started listening on topic: {WEBHOOK_TOPIC}")

    try:
        while True:
            batch = await consumer.getmany(timeout_ms=500, max_records=50)
            tasks = []
            for tp, msgs in batch.items():
                for m in msgs:
                    payload = m.value
                    async def handle(rt=payload):
                        async with AsyncSessionLocal() as db:
                            await process_message(rt, db, producer)
                    tasks.append(asyncio.create_task(handle()))
            if tasks:
                await asyncio.gather(*tasks)
            await asyncio.sleep(0.05)
    finally:
        await consumer.stop()
        await producer.stop()

if __name__ == "__main__":
    asyncio.run(main())
