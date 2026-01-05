# consumer/push_worker.py
import asyncio
import os
import logging
import orjson
from datetime import datetime, timezone
import json
from aiokafka import AIOKafkaConsumer
from sqlalchemy import select, update
from database import AsyncSessionLocal
from models.transaction_models import SYSUserDevices
from .firebase_manager import load_firebase_app

from firebase_admin import messaging  # FIXED

LOG = logging.getLogger("push-worker")
logging.basicConfig(level=logging.INFO)

import warnings
from sqlalchemy.exc import SAWarning
warnings.filterwarnings("ignore", category=SAWarning)

KAFKA_BOOTSTRAP = os.environ.get("KAFKA_BOOTSTRAP", "localhost:9092")
TOPIC_PUSH = os.environ.get("TOPIC_PUSH", "msg.dispatch.requested.push")
GROUP_ID = os.environ.get("PUSH_WORKER_GROUP", "push-workers")

# ---------------------------- FIREBASE SENDERS ----------------------------

async def send_to_token(token: str, title: str, body: str, app):
    message = messaging.Message(
        notification=messaging.Notification(title=title, body=body),
        token=token
    )
    return await asyncio.to_thread(messaging.send, message, app=app)


async def send_multicast(tokens: list[str], title: str, body: str, app):
    messages = [
        messaging.Message(
            notification=messaging.Notification(title=title, body=body),
            token=t
        )
        for t in tokens
    ]
    return await asyncio.to_thread(messaging.send_each, messages, app=app)


async def send_push_to_user1(user_id: int, title: str, body: str, db, app):
    q = await db.execute(
        select(SYSUserDevices.DeviceToken)
        .where(SYSUserDevices.UserId == user_id, SYSUserDevices.IsActive == True)
    )
    tokens = q.scalars().all()

    if not tokens:
        LOG.info("No active devices found for user %s", user_id)
        return {"sent": 0, "tokens": []}

    return await send_push_to_multiple1(tokens, title, body, app=app, db=db, user_id=user_id)


async def send_push_to_multiple1(tokens: list[str], title: str, body: str, app, db=None, user_id=None):
    results = {"sent": 0, "failed": 0, "invalid_removed": 0}
    CHUNK = 400

    for i in range(0, len(tokens), CHUNK):
        chunk = tokens[i:i+CHUNK]
        try:
            resp = await send_multicast(chunk, title, body, app)

            results["sent"] += resp.success_count
            results["failed"] += resp.failure_count

            # handle failures
            for idx, resp_item in enumerate(resp.responses):
                if not resp_item.success:
                    msg = str(resp_item.exception)
                    token = chunk[idx]

                    if "NotRegistered" in msg or "registration-token-not-registered" in msg:
                        if db:
                            await db.execute(
                                update(SYSUserDevices)
                                .where(SYSUserDevices.DeviceToken == token)
                                .values(IsActive=False, ModifiedDatetime=datetime.utcnow(), ModifiedBy=user_id)
                            )
                            await db.commit()
                            results["invalid_removed"] += 1
                            LOG.info("Invalid token deactivated %s", token)
        except Exception as e:
            LOG.exception("Multicast failed: %s", e)

            # fallback: per token
            for token in chunk:
                try:
                    await send_to_token(token, title, body, app)
                except Exception:
                    results["failed"] += 1

    return results


# ---------------------------- EVENT HANDLER ----------------------------

async def handle_event(evt: dict):
    payload = evt.get("payload") or {}

    title = payload.get("title") or payload.get("Title") or payload.get("subject") or "Notification"
    body = payload.get("body") or payload.get("Body") or payload.get("message") or ""

    user_id = payload.get("user_id") or payload.get("UserId")
    tokens = payload.get("tokens") or payload.get("device_tokens")

    # FIXED: extract required parameters
    channel = evt.get("channel")
    provider = evt.get("provider")
    org_id = evt.get("organization_id")

    # Load Firebase app for this organization
    app = await load_firebase_app(channel, provider, org_id)
    if not app:
        LOG.error("Firebase app could not be loaded")
        return

    async with AsyncSessionLocal() as db:
        try:
            if user_id:
                res = await send_push_to_user1(user_id, title, body, db, app)
                LOG.info("Push to user %s result: %s", user_id, res)

            elif tokens:
                if isinstance(tokens, str):
                    tokens = [t.strip() for t in tokens.split(",") if t.strip()]

                res = await send_push_to_multiple1(tokens, title, body, app=app, db=db)
                LOG.info("Push to tokens result: %s", res)

            else:
                LOG.warning("No tokens or user_id in event: %s", evt)

        except Exception as e:
            LOG.exception("Error handling event: %s", e)


# ---------------------------- KAFKA CONSUMER ----------------------------

async def consume():
    consumer = AIOKafkaConsumer(
        TOPIC_PUSH,
        bootstrap_servers=KAFKA_BOOTSTRAP,
        group_id=GROUP_ID,
        value_deserializer=orjson.loads,
        enable_auto_commit=True,
    )

    await consumer.start()
    LOG.info("Push worker started")

    try:
        async for msg in consumer:
            evt = msg.value
            await handle_event(evt)
    finally:
        await consumer.stop()


if __name__ == "__main__":
    asyncio.run(consume())
