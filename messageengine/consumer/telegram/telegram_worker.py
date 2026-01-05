import asyncio
import orjson
import time
from aiokafka import AIOKafkaConsumer, AIOKafkaProducer
from messageengine.consumer.telegram.telegram_adapter import TelegramProvider
from common.errors import RetryableError, NonRetryableError
from datetime import datetime
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
from models.transaction_models import STPProvider, STPORGProviderConnectionDetails
import logging
import warnings
from sqlalchemy.exc import SAWarning
from common.config import env

logging.basicConfig(level=logging.INFO)
for noisy in ["hpack", "h2", "httpx", "urllib3", "msal", "passlib", "authority"]:
    logging.getLogger(noisy).setLevel(logging.WARNING)
 
warnings.filterwarnings("ignore", category=SAWarning)

KAFKA_BROKERS = "redpanda:9092"
TOPIC_IN = "msg.dispatch.requested.telegram"
TOPIC_OUT = "msg.dispatch.outcome"
TOPIC_DLQ = "dlq.msg.dispatch.telegram"
MAX_ATTEMPTS = 3

# DB Setup
# DATABASE_URL = "postgresql+psycopg2://postgres:root@192.168.11.110:5432/DigiNotifications"
DATABASE_URL = env("MESSAGE_DATABASE_URL")
engine = create_engine(DATABASE_URL)
Session = sessionmaker(bind=engine)

async def get_provider_credentials(channel: str, provider: str, organization_id: int):
    """Fetch Telegram credentials from DB"""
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
    """Build Telegram provider from credentials"""
    return TelegramProvider(
        bot_token=creds["Bot_token"]
    )

async def main():
    print("Starting Telegram worker...")
    consumer = AIOKafkaConsumer(TOPIC_IN, bootstrap_servers=KAFKA_BROKERS, group_id="telegram-workers")
    producer = AIOKafkaProducer(bootstrap_servers=KAFKA_BROKERS)
    await consumer.start()
    await producer.start()

    try:
        while True:
            batch = await consumer.getmany(timeout_ms=500, max_records=100)
            print("Received batch:", {tp: len(msgs) for tp, msgs in batch.items()})

            tasks = []
            for tp, msgs in batch.items():
                for m in msgs:
                    route = orjson.loads(m.value)

                    async def handle(rt=route):
                        payload = rt.get("payload") if isinstance(rt, dict) else None
                        if payload is None:
                            payload = rt

                        to = payload.get("to")  # chat_id for Telegram
                        content = payload.get("content")
                        message_queue_recid = rt.get("recid") or payload.get("recid")
                        provider_name = rt.get("provider")
                        channel_name = rt.get("channel")
                        organization_id = rt.get("organization_id")

                        if not content or not to:
                            dlq = {"route": rt, "reason": "missing_content_or_to"}
                            await producer.send_and_wait(TOPIC_DLQ, orjson.dumps(dlq))
                            return

                        creds = await get_provider_credentials(channel_name, provider_name, organization_id)
                        if not creds:
                            dlq = {"route": rt, "reason": "missing_credentials"}
                            await producer.send_and_wait(TOPIC_DLQ, orjson.dumps(dlq))
                            return

                        provider = build_provider(creds)

                        attempts = 0
                        start_ts = None
                        while attempts < MAX_ATTEMPTS:
                            attempts += 1
                            try:
                                print(f"Sending Telegram to: {to}")
                                if start_ts is None:
                                    start_ts = time.time()
                                print(f"Attempt {attempts} for message to {to} and content {content}")
                                provider_msg_id, raw = await provider.send(to, content)
                                print(f"Sent Telegram to: {to}, provider_msg_id: {provider_msg_id}")
                                
                                end_ts = time.time()
                                duration_ms = int((end_ts - start_ts) * 1000)

                                out = {
                                    "status": "SENT",
                                    "provider_message_id": provider_msg_id,
                                    "message_id": rt.get("message_id"),
                                    "started_at": start_ts,
                                    "completed_at": end_ts,
                                    "duration_ms": duration_ms,
                                    "message_queue_recid": message_queue_recid
                                }
                                await producer.send_and_wait(TOPIC_OUT, orjson.dumps(out))
                                return

                            except RetryableError:
                                await asyncio.sleep(min(2**attempts * 0.1, 2.0))
                                continue

                            except NonRetryableError as e:
                                end_ts = time.time()
                                duration_ms = int((end_ts - start_ts) * 1000) if start_ts else None
                                out = {
                                    "status": "FAILED",
                                    "error": str(e),
                                    "message_id": rt.get("message_id"),
                                    "started_at": start_ts,
                                    "completed_at": end_ts,
                                    "duration_ms": duration_ms,
                                    "message_queue_recid": message_queue_recid
                                }
                                await producer.send_and_wait(TOPIC_OUT, orjson.dumps(out))
                                break

                        dlq = {"route": rt, "reason": "max_attempts"}
                        await producer.send_and_wait(TOPIC_DLQ, orjson.dumps(dlq))

                    tasks.append(asyncio.create_task(handle()))

            if tasks:
                await asyncio.gather(*tasks)
            await asyncio.sleep(0.01)

    finally:
        await consumer.stop()
        await producer.stop()

if __name__ == "__main__":
    asyncio.run(main())