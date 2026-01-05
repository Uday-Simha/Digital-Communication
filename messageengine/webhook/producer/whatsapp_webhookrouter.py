import json
import orjson
from fastapi import APIRouter, Request, HTTPException, FastAPI  # Import FastAPI
from datetime import datetime, timezone
from aiokafka import AIOKafkaProducer
import os

whatsapp_webhook_router = APIRouter()
KAFKA_BOOTSTRAP = os.environ.get("KAFKA_BOOTSTRAP", "redpanda:9092")
WEBHOOK_TOPIC = os.environ.get("WHATSAPP_WEBHOOK_TOPIC", "msg.webhook.whatsapp.events")
DLQ_TOPIC = os.environ.get("WHATSAPP_WEBHOOK_DLQ_TOPIC", "dlq.webhook.whatsapp.events")
EVENT_STATUS_MAP = {
    "sent": "Sent",
    "delivered": "Delivered",
    "read": "Read",
    "failed": "Failed"
}
producer: AIOKafkaProducer | None = None

async def start_producer():
    global producer
    if producer is None:
        try:
            producer = AIOKafkaProducer(
                bootstrap_servers=KAFKA_BOOTSTRAP,
                value_serializer=lambda v: orjson.dumps(v)
            )
            await producer.start()  # Ensure this starts successfully
        except Exception as exc:
            # Handle startup errors (log them, but don't leave producer as None)
            print(f"Failed to start Kafka producer: {exc}")
            raise

async def stop_producer():
    global producer
    if producer is not None:
        await producer.stop()

# Attach startup/shutdown events to the router (or FastAPI app)
# If using a FastAPI app instance, replace `whatsapp_webhook_router` with `app`
@whatsapp_webhook_router.on_event("startup")
async def startup():
    await start_producer()

@whatsapp_webhook_router.on_event("shutdown")
async def shutdown():
    await stop_producer()

@whatsapp_webhook_router.post("/api/whatsapp/webhook/{organization_id}/", tags=["WhatsApp Webhook"])
async def handle_whatsapp_webhook(organization_id: int, request: Request):
    try:
        body_bytes = await request.body()
        print(f"[Webhook] Received body: {body_bytes.decode('utf-8', errors='replace')}")
        content_type = request.headers.get("content-type", "")
        if not body_bytes:
            raise HTTPException(status_code=400, detail="Empty payload")
        
        # Parse payload based on content type
        if "application/json" in content_type:
            payload = await request.json()
        elif "application/x-www-form-urlencoded" in content_type:
            form = await request.form()
            payload = dict(form)
        else:
            try:
                payload = json.loads(body_bytes.decode("utf-8"))
            except Exception:
                from urllib.parse import parse_qsl
                payload = dict(parse_qsl(body_bytes.decode("utf-8")))
        
        # Validate required fields
        message_id = payload.get("id")
        raw_status = payload.get("statusString")
        if not message_id or not raw_status:
            raise HTTPException(status_code=400, detail="Missing message id or status in payload")
        
        # Map status
        mapped_status = EVENT_STATUS_MAP.get(str(raw_status).lower(), "Unknown")
        
        # Prepare Kafka message
        kafka_message = {
            "organization_id": organization_id,
            "event": raw_status,
            "mapped_status": mapped_status,
            "message_id": message_id,
            "raw_payload": payload,
            "received_at": datetime.now(timezone.utc).isoformat(),
            "source": "wati"
        }
        
        # Send to Kafka (producer should now be initialized)
        if producer is None:
            raise HTTPException(status_code=503, detail="Producer not available")
        await producer.send_and_wait(WEBHOOK_TOPIC, kafka_message)
        
        return {"status": "queued", "message_id": message_id, "organization_id": organization_id}
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to process webhook: {exc}")