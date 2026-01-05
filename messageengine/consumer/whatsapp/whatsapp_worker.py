
import asyncio
import orjson
import time
from aiokafka import AIOKafkaConsumer, AIOKafkaProducer
from messageengine.consumer.whatsapp.wati_adapter import WATIProvider
from common.errors import RetryableError, NonRetryableError
from datetime import datetime
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
from models.transaction_models import STPProvider, STPORGProviderConnectionDetails
from common.config import env
import logging
import warnings
from sqlalchemy.exc import SAWarning

logging.basicConfig(level=logging.INFO)
for noisy in ["hpack", "h2", "httpx", "urllib3", "msal", "passlib", "authority"]:
    logging.getLogger(noisy).setLevel(logging.WARNING)
 
warnings.filterwarnings("ignore", category=SAWarning)

KAFKA_BROKERS = "redpanda:9092"
TOPIC_IN = "msg.dispatch.requested.whatsapp"
TOPIC_OUT = "msg.dispatch.outcome"
TOPIC_DLQ = "dlq.msg.dispatch.whatsapp"
MAX_ATTEMPTS = 3

# DB Setup with connection pooling and liveness checks
# DATABASE_URL = "postgresql+psycopg2://postgres:root@192.168.11.110:5432/DigiNotifications"
DATABASE_URL = env("MESSAGE_DATABASE_URL")
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    pool_recycle=300  # Adjust based on your DB's idle timeout
)
Session = sessionmaker(bind=engine)

async def get_provider_credentials(channel: str, provider: str, organization_id: int):
    """Fetch WATI credentials from DB"""
    session = Session()
    try:
        result = (
            session.query(STPORGProviderConnectionDetails)
            .join(STPProvider, STPProvider.ProviderId == STPORGProviderConnectionDetails.ProviderId)
            .filter(
                STPProvider.ChannelId == channel,
                STPORGProviderConnectionDetails.ProviderId == provider,
                STPORGProviderConnectionDetails.OrganizationId == organization_id,
                STPORGProviderConnectionDetails.IsActive == True
            )
            .first()
        )
        if result and result.payloadData:
            return result.payloadData
        return None
    finally:
        session.close()

def build_provider(creds: dict):
    """Build WATI provider from credentials"""
    return WATIProvider(
        api_key=creds["API_KEY"],
        cookie=creds["Cookie"],
        tenant_id=creds["TenantId"],
        from_number=creds["PhoneNo"]
    )

async def handle(rt, producer):  # Add 'producer' as a parameter
    """Process a single message route with error handling"""
    # Extract message details
    payload = rt.get("payload") if isinstance(rt, dict) else None
    if payload is None:
        payload = rt
    to = payload.get("to")
    content = payload.get("content")
    message_queue_recid = rt.get("recid") or payload.get("recid")
    provider_name = rt.get("provider")
    channel_name = rt.get("channel")
    organization_id = rt.get("organization_id")
    start_ts = None  # Initialize timestamp

    # Validate required fields
    if not content or not to:
        dlq = {
            "route": rt,
            "reason": "missing_content_or_to",
            "message_queue_recid": message_queue_recid
        }
        # Use the passed 'producer' instance
        await producer.send_and_wait(TOPIC_DLQ, orjson.dumps(dlq))
        return

    try:
        # Fetch provider credentials from DB
        creds = await get_provider_credentials(channel_name, provider_name, organization_id)
        if not creds:
            dlq = {
                "route": rt,
                "reason": "missing_credentials",
                "message_queue_recid": message_queue_recid
            }
            await producer.send_and_wait(TOPIC_DLQ, orjson.dumps(dlq))  # Use passed producer
            return

        # Initialize provider
        provider_instance = build_provider(creds)  # Rename to avoid shadowing the 'producer' parameter

        # Attempt to send message with retries
        attempts = 0
        while attempts < MAX_ATTEMPTS:
            attempts += 1
            try:
                print(f"Sending WhatsApp to: {to}")
                if start_ts is None:
                    start_ts = time.time()
                print(f"Attempt {attempts} for message to {to} and content {content}")
                provider_msg_id, raw = await provider_instance.send(to, content)  # Use provider_instance
                print(f"Sent WhatsApp to: {to}, provider_msg_id: {provider_msg_id}")
                
                end_ts = time.time()
                duration_ms = int((end_ts - start_ts) * 1000)
                out = {
                    "status": "SENT",
                    "provider_message_id": provider_msg_id,
                    "message_id": provider_msg_id,
                    "started_at": start_ts,
                    "completed_at": end_ts,
                    "duration_ms": duration_ms,
                    "message_queue_recid": message_queue_recid
                }
                await producer.send_and_wait(TOPIC_OUT, orjson.dumps(out))  # Use passed producer
                return
            except RetryableError:
                # Calculate sleep time (exponential backoff with max 2s)
                sleep_time = min(2**attempts * 0.1, 2.0)
                await asyncio.sleep(sleep_time)
                continue
            except NonRetryableError as e:
                break

        # Max attempts reached; send to DLQ
        end_ts = time.time()
        duration_ms = int((end_ts - start_ts) * 1000) if start_ts else None
        dlq = {
            "route": rt,
            "reason": "max_attempts",
            "message_queue_recid": message_queue_recid,
            "started_at": start_ts,
            "completed_at": end_ts,
            "duration_ms": duration_ms
        }
        await producer.send_and_wait(TOPIC_DLQ, orjson.dumps(dlq))  # Use passed producer

    except OperationalError as e_db:
        print(f"Database connection error for route {rt}: {e_db}")
    except Exception as e:
        print(f"Unexpected error handling route {rt}: {e}")

async def main():
    print("Starting WhatsApp worker...")
    # Initialize consumer and producer
    consumer = AIOKafkaConsumer(TOPIC_IN, bootstrap_servers=KAFKA_BROKERS, group_id="whatsapp-workers")
    producer = AIOKafkaProducer(bootstrap_servers=KAFKA_BROKERS)  # Local producer instance
    
    await consumer.start()
    await producer.start()  # Start the producer

    try:
        while True:
            batch = await consumer.getmany(timeout_ms=500, max_records=100)
            print("Received batch:", {tp: len(msgs) for tp, msgs in batch.items()})
            tasks = []
            
            for tp, msgs in batch.items():
                for m in msgs:
                    route = orjson.loads(m.value)
                    # Pass the local 'producer' to the handle function
                    tasks.append(asyncio.create_task(handle(route, producer)))  # Pass producer here
            
            if tasks:
                await asyncio.gather(*tasks)  # Process tasks
            
            await asyncio.sleep(0.01)  # Prevent excessive polling
            
    finally:
        await consumer.stop()
        await producer.stop()  # Stop the producer
        print("Worker stopped gracefully.")

if __name__ == "__main__":
    asyncio.run(main())