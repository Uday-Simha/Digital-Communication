# consumer/email_worker.py
import asyncio, orjson, time
from dotenv import load_dotenv
import os

from aiokafka import AIOKafkaConsumer, AIOKafkaProducer
from messageengine.consumer.email.brevo_adapter import BrevoEmail
from common.errors import RetryableError, NonRetryableError
from common.config import env
from datetime import datetime
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
from models.transaction_models import STPProvider, STPORGProviderConnectionDetails  # adjust import as per your project
from messageengine.consumer.limit_utils import get_sender_identity, get_effective_limits
from messageengine.consumer.redis_limiter import reserve_token
from messageengine.consumer.quota_manager import get_or_create_ledger, update_ledger_on_send
import logging
import warnings
from sqlalchemy.exc import SAWarning
logging.basicConfig(level=logging.INFO)
for noisy in ["hpack", "h2", "httpx", "urllib3", "msal", "passlib", "authority"]:
    logging.getLogger(noisy).setLevel(logging.WARNING)
 
warnings.filterwarnings("ignore", category=SAWarning)

load_dotenv()

KAFKA_BROKERS = "192.168.11.128:9092"
TOPIC_IN = "msg.dispatch.requested.email"
TOPIC_OUT = "msg.dispatch.outcome"
TOPIC_DLQ = "dlq.msg.dispatch.email"
MAX_ATTEMPTS = 3

# DB Setup
# DATABASE_URL = "postgresql+psycopg2://postgres:root@192.168.11.110:5432/DigiNotifications"

DATABASE_URL = os.getenv("MESSAGE_DATABASE_URL")
print("Using MESSAGE_DATABASE_URL:", DATABASE_URL)
# engine = create_engine(DATABASE_URL)
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    pool_recycle=300,     
)
Session = sessionmaker(bind=engine)

# ----------------------------------------------------------------
async def get_provider_credentials(channel: str, provider: str, organization_id: int):
    """
    Fetch provider credentials from DB based on channel, provider, and organization ID.
    Returns a dictionary of credentials (payloadData).
    """
    session = Session()
    try:
        # Fetch provider details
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
            print(f"Fetched credentials for Provider={provider}, Org={organization_id}")
            return result.payloadData
        else:
            print(f"No active provider credentials found for {provider} in Org {organization_id}")
            return None
    finally:
        session.close()
# ----------------------------------------------------------------

def build_provider(api_key: str):
    """Build and return provider adapter using given API key"""
    return BrevoEmail(api_key) if api_key else None

# ----------------------------------------------------------------
async def main():
    print("Starting email worker...")
    consumer = AIOKafkaConsumer(TOPIC_IN, bootstrap_servers=KAFKA_BROKERS, group_id="email-workers")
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

                        to_addr = payload.get("to")
                        content = payload.get("content")
                        cc = payload.get("cc", [])
                        bcc = payload.get("bcc", [])
                        message_queue_recid = rt.get("recid") or payload.get("recid")
                        provider_name = rt.get("provider")
                        channel_name = rt.get("channel")
                        organization_id = rt.get("organization_id")  # adjust as per payload

                        if not content or not to_addr:
                            dlq = {"route": rt, "reason": "missing_content_or_to"}
                            await producer.send_and_wait(TOPIC_DLQ, orjson.dumps(dlq))
                            return

                        # Fetch provider credentials dynamically
                        creds = await get_provider_credentials(channel_name, provider_name, organization_id)
                        if not creds or "BREVO_API_KEY" not in creds:
                            dlq = {"route": rt, "reason": "missing_credentials"}
                            await producer.send_and_wait(TOPIC_DLQ, orjson.dumps(dlq))
                            return

                        api_key = creds["BREVO_API_KEY"]
                        provider = build_provider(api_key)

                        # Resolve sender identity and effective limits
                        db_session = Session()

                        requested_sender = payload.get("from") or payload.get("sender_key") or None
                        sender = None
                        try:
                            sender = get_sender_identity(db_session, organization_id, channel_name, provider_name, requested_sender)
                        except Exception as e:
                            print("Sender lookup failed:", e)

                        # If sender meta provides a default email/from, use when payload missing
                        if not payload.get("from") and sender and sender.get("meta"):
                            payload_from_meta = sender["meta"].get("from") if isinstance(sender["meta"], dict) else None
                            if payload_from_meta:
                                payload["from"] = payload_from_meta

                        # Check effective limits (DB)
                        try:
                            limits = get_effective_limits(db_session, organization_id, channel_name, provider_name, sender["sender_key"] if sender else None)
                        except Exception as e:
                            print("Error fetching limits, proceeding without enforcement:", e)
                            limits = {"source": "none", "per_second": None, "per_minute": None, "per_hour": None, "per_day": None, "per_month": None}

                        db_session.close()

                        # Determine if there are runtime limits to enforce
                        limit_present = any(limits.get(k) for k in ("per_second", "per_minute", "per_hour", "per_day", "per_month")) and limits.get("source") != "none"

                        # Determine scope_type and scope_id based on returned limits metadata
                        scope_type = "tenant"
                        scope_id = None
                        if limit_present and (limits.get("source") == "override" or limits.get("source") == "profile_rule"):
                            sk = limits.get("scope_key")
                            sid = limits.get("scope_id")
                            if sk == 'SenderId' and sid:
                                scope_type = 'sender'; scope_id = sid
                            elif sk == 'Campaign' and sid:
                                scope_type = 'campaign'; scope_id = sid
                            elif sk == 'Provider' and sid:
                                scope_type = 'provider'; scope_id = sid
                            elif sk == 'Tenant':
                                scope_type = 'tenant'; scope_id = None

                        # Check ALL configured periods (second, minute, hour, day, month). Only allow send if all pass.
                        if limit_present:
                            periods_to_check = [
                                ("per_second", "second"),
                                ("per_minute", "minute"),
                                ("per_hour", "hour"),
                                ("per_day", "day"),
                                ("per_month", "month"),
                            ]
                            all_allowed = True
                            first_denial = None

                            for limit_key, period_name in periods_to_check:
                                period_limit = limits.get(limit_key)
                                if not period_limit:
                                    continue  # No limit set for this period

                                allowed, info = await reserve_token(
                                    organization_id, 
                                    channel_name, 
                                    provider_name, 
                                    scope_type, 
                                    scope_id or "", 
                                    period_name, 
                                    int(period_limit), 
                                    amount=1
                                )
                                if not allowed:
                                    all_allowed = False
                                    if not first_denial:
                                        first_denial = {"period": period_name, "limit": period_limit, "info": info}

                            if not all_allowed:
                                dlq = {"route": rt, "reason": "limit_exceeded", "denied_period": first_denial}
                                await producer.send_and_wait(TOPIC_DLQ, orjson.dumps(dlq))
                                return

                        attempts = 0
                        start_ts = None
                        while attempts < MAX_ATTEMPTS:
                            attempts += 1
                            try:
                                print(f"Sending email to: {to_addr}")
                                if start_ts is None:
                                    start_ts = time.time()

                                subject = content.get("subject")
                                html = content.get("html")
                                frm = payload.get("from", creds.get("Email"))
                                provider_msg_id, raw = await provider.send(to_addr, subject, html, frm, cc=cc, bcc=bcc)

                                end_ts = time.time()
                                duration_ms = int((end_ts - start_ts) * 1000)

                                out = {
                                    "status": "SENT",
                                    "provider_message_id": provider_msg_id,
                                    "message_id": provider_msg_id,
                                    "started_at": start_ts,
                                    "completed_at": end_ts,
                                    "duration_ms": duration_ms,
                                    "message_queue_recid": message_queue_recid,
                                }
                                
                                # Optional: Update ledger for this message (persistent recording)
                                # This allows audit trail and recovery even if Redis is flushed
                                if limit_present:
                                    try:
                                        ledger_db = Session()
                                        from datetime import datetime as dt
                                        ledger_result = update_ledger_on_send(
                                            ledger_db,
                                            organization_id,
                                            channel_name,
                                            provider_name,
                                            scope_type,
                                            scope_id,
                                            "day",  # or detect from limits period
                                            dt.utcnow(),
                                            int(limits.get("per_day") or 10000),
                                            amount=1
                                        )
                                        ledger_db.close()
                                    except Exception as e:
                                        print(f"Ledger update failed (non-blocking): {e}")
                                
                                await producer.send_and_wait(TOPIC_OUT, orjson.dumps(out))
                                return

                            except RetryableError:
                                await asyncio.sleep(min(2**attempts * 0.1, 2.0))
                                continue

                            except NonRetryableError:
                                end_ts = time.time()
                                duration_ms = int((end_ts - start_ts) * 1000)
                                out = {
                                    "status": "FAILED",
                                    "error": "NonRetryable",
                                    "message_id": None,
                                    "started_at": start_ts,
                                    "completed_at": end_ts,
                                    "duration_ms": duration_ms,
                                    "message_queue_recid": message_queue_recid,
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



# python3 -m consumer.email_worker
# set PYTHONPATH=.
# celery -A messageengine.producer.celery_app beat --loglevel=info
# celery -A messageengine.producer.celery_app worker --loglevel=info --pool=solo
# celery -A messageengine.producer.celery_app worker --loglevel=info --pool=prefork --concurrency=5
# python3 -m consumer.status_updater
# python3 cpu_usage_monitor.py
#  sqlacodegen_v2 "postgresql+psycopg://postgres:root@192.168.11.110:5432/DigiNotifications?client_encoding=utf8" --outfile models/transaction_models.py



# async def main():
#     provider = build_provider()
#     consumer = AIOKafkaConsumer(TOPIC_IN, bootstrap_servers=KAFKA_BROKERS, group_id="email-workers")
#     producer = AIOKafkaProducer(bootstrap_servers=KAFKA_BROKERS)
#     await consumer.start(); await producer.start()
#     try:
#         while True:
#             batch = await consumer.getmany(timeout_ms=500, max_records=100)
#             print("Received batch:", {tp: len(msgs) for tp, msgs in batch.items()})
#             tasks = []
#             for tp, msgs in batch.items():
#                 for m in msgs:
#                     route = orjson.loads(m.value)
#                     async def handle(rt=route):
#                         attempts = 0
#                         while attempts < MAX_ATTEMPTS:
#                             attempts += 1
#                             try:
#                                 print("Sending email to:", rt["to"])
#                                 subject = rt["content"].get("subject", "(no subject)")
#                                 html = rt["content"].get("html", "<p>(empty)</p>")
#                                 frm = rt["content"].get("from", "noreply@example.com")
#                                 sid, raw = await provider.send(rt["to"], subject, html, frm)
#                                 out = {"status": "SENT", "provider_message_id": sid}
#                                 await producer.send_and_wait(TOPIC_OUT, orjson.dumps(out))
#                                 return
#                             except RetryableError:
#                                 await asyncio.sleep(min(2**attempts * 0.1, 2.0))
#                                 continue
#                             except NonRetryableError:
#                                 break
#                         dlq = {"route": rt, "reason": "max_attempts"}
#                         await producer.send_and_wait(TOPIC_DLQ, orjson.dumps(dlq))
#                     tasks.append(asyncio.create_task(handle()))
#             if tasks: await asyncio.gather(*tasks)
#             await asyncio.sleep(0.01)
#     finally:
#         await consumer.stop(); await producer.stop()