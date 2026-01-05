# webhook_router.py
import orjson
import os
import httpx
from fastapi import APIRouter, Depends, Request, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from database.session import get_async_session
from aiokafka import AIOKafkaProducer
from pydantic import BaseModel
from typing import Any, Optional
from datetime import datetime,timezone

from models.transaction_models import SYSMessageQueue
webhook_router = APIRouter()

# Kafka config
KAFKA_BOOTSTRAP = os.environ.get("KAFKA_BOOTSTRAP", "redpanda:9092")
WEBHOOK_TOPIC = os.environ.get("WEBHOOK_TOPIC", "msg.webhook.email.events")


# Event to status mapping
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

# Kafka producer instance
producer: AIOKafkaProducer | None = None


async def start_producer():
    global producer
    if producer is None:
        producer = AIOKafkaProducer(
            bootstrap_servers=KAFKA_BOOTSTRAP,
            value_serializer=lambda v: orjson.dumps(v)
        )
        await producer.start()


async def stop_producer():
    global producer
    if producer is not None:
        await producer.stop()


@webhook_router.post("/api/brevo/email/webhook/{organization_id}/", tags=["Email Webhook"])
async def handle_webhook(organization_id: int, request: Request, db: AsyncSession = Depends(get_async_session)):
    """
    Receives Brevo webhook event.
    1. Publishes to Kafka.
    2. Forwards the payload to the configured callback URL.
    """
    try:
        payload = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid JSON payload")

    event = payload.get("event")
    message_id = payload.get("message-id") or payload.get("messageId")

    if not event or not message_id:
        raise HTTPException(status_code=400, detail="Missing 'event' or 'message-id'")

    status = EVENT_STATUS_MAP.get(event.lower(), "Unknown")

    kafka_message = {
        "organization_id": organization_id,
        "event": event,
        "mapped_status": status,
        "message_id": message_id,
        "raw_payload": payload,
        "source": "brevo",
    }

    print(f"[Webhook] Received event='{event}' for org={organization_id}, msg_id={message_id}")

    # Send to Kafka
    global producer
    if producer is None:
        raise HTTPException(status_code=503, detail="Kafka producer not available")

    try:
        await producer.send_and_wait(WEBHOOK_TOPIC, kafka_message)
        print(f"[Webhook] Published message {message_id} to Kafka topic {WEBHOOK_TOPIC}")
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to publish event: {exc}")

    
    # Return combined result
    return {
        "status": "queued",
        "message_id": message_id,
        "organization_id": organization_id,
    }


class SYSMessageQueueCreate(BaseModel):
    ScheduledDateTime: datetime
    Status: str
    TransactionType: str
    OrganizationId: int
    Payload: Optional[Any] = None
    Channel: Optional[str] = None
    DISMessageId: Optional[str] = None
    Provider: Optional[str] = None
    TransactionId: Optional[int] = None
    ContactId: Optional[int] = None
    IsActive: Optional[bool] = True

    # class Config:
    #     orm_mode  = True
    model_config = {"from_attributes": True}

@webhook_router.post("/api/v1/message-queue/", tags=["Message Queue"])
async def create_message_queue_entry(
    request: SYSMessageQueueCreate,
    session: AsyncSession = Depends(get_async_session)
):
    try:
        scheduled_dt = (
            request.ScheduledDateTime.astimezone(timezone.utc).replace(tzinfo=None)
            if request.ScheduledDateTime.tzinfo else request.ScheduledDateTime
        )
        new_entry = SYSMessageQueue(
            ScheduledDateTime=scheduled_dt,
            Status=request.Status,
            TransactionType=request.TransactionType,
            OrganizationId=request.OrganizationId,
            Payload=request.Payload,
            Channel=request.Channel,
            DISMessageId=request.DISMessageId,
            Provider=request.Provider,
            TransactionId=request.TransactionId,
            ContactId=request.ContactId,
            IsActive=request.IsActive,
        )

        session.add(new_entry)
        await session.commit()
        await session.refresh(new_entry)

        return {
            "message": "Message queued successfully",
            "data": {
                "MessageId": new_entry.MessageId,
                "RecId": new_entry.RecId,
                "Status": new_entry.Status,
                "TransactionType": new_entry.TransactionType,
                "OrganizationId": new_entry.OrganizationId
            }
        }

    except Exception as e:
        await session.rollback()
        raise HTTPException(status_code=500, detail=str(e))