
import asyncio
import os
import orjson
from datetime import datetime
from aiokafka import AIOKafkaConsumer, AIOKafkaProducer
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models.transaction_models import SYSMessageQueue, SYSMessageLogs, SYSMessageMetrics
# adjust URL to your DB connection (same as producer)
from common.config import env
import logging
import warnings
from sqlalchemy.exc import SAWarning

logging.basicConfig(level=logging.INFO)
for noisy in ["hpack", "h2", "httpx", "urllib3", "msal", "passlib", "authority"]:
    logging.getLogger(noisy).setLevel(logging.WARNING)
 
warnings.filterwarnings("ignore", category=SAWarning)

# DATABASE_URL = "postgresql+psycopg2://postgres:root@192.168.11.110:5432/DigiNotifications"
DATABASE_URL = env("MESSAGE_DATABASE_URL")
engine = create_engine(DATABASE_URL)
Session = sessionmaker(bind=engine)


KAFKA_BOOTSTRAP = "redpanda:9092"
TOPIC_UPDATE_MSGID = "msg.dispatch.update_messageid"
KAFKA_BROKERS = "redpanda:9092"
TOPIC_OUT = "msg.dispatch.outcome"
TOPIC_DLQ = "dlq.msg.dispatch.email"
async def publish_update_event(producer: AIOKafkaProducer, org_id: int, campaign_id: int, contact_id: int, new_message_id: str, channel: str = None):
    payload = {
        "organization_id": org_id,
        "campaign_id": campaign_id,
        "contact_id": contact_id,
        "new_message_id": new_message_id,
        "channel": channel,
    }
    await producer.send_and_wait(TOPIC_UPDATE_MSGID, orjson.dumps(payload))



async def process_msg(value: bytes,producer: AIOKafkaProducer):
    data = orjson.loads(value)
    message_id = data.get("message_id") or data.get("MessageId")
    status = data.get("status")
    started = data.get("started_at")
    completed = data.get("completed_at")
    duration_ms = data.get("duration_ms")
    message_queue_recid = data.get("message_queue_recid")

    session = Session()
    try:
        # update SYSMessageQueue status
        if message_id:
            print(f"Updating status for MessageId: {message_id} to {status} and {message_queue_recid}")
            mq = session.query(SYSMessageQueue).filter_by(RecId=message_queue_recid).first()
            if mq:
                if status == "SENT":
                    mq.Status = "Completed"
                    mq.DISMessageId= message_id
                elif status == "FAILED":
                    mq.Status = "Failed"
                    mq.DISMessageId= message_id
                else:
                    mq.Status = status
                session.add(mq)

                # insert a log row (one log per outcome event)
                log = SYSMessageLogs()
                # minimally populate fields that exist on model; expand as needed
                log.MessageId = message_id
                log.Channel = mq.Channel 
                log.CampaginId = mq.TransactionId 
                log.Status = status 
                log.EventType = mq.TransactionType 
                log.OrganizationId = mq.OrganizationId
                log.IsActive = True
                session.add(log)

                # insert metrics record: store start and end times
                metrics = SYSMessageMetrics()
                metrics.MessageId = message_id or None
                metrics.EventType = log.EventType
                metrics.OrganizationId = mq.OrganizationId
                if started:
                    metrics.CreatedDatetime = datetime.fromtimestamp(started)
                if completed:
                    metrics.ModifiedDatetime = datetime.fromtimestamp(completed)
                # NOTE: Duration column in current model is DateTime — recommended to migrate to numeric (ms).
                # For now we won't populate Duration (or you can store seconds as a timestamp hack).
                session.add(metrics)

                session.commit()
                
                await publish_update_event(producer, mq.OrganizationId, mq.TransactionId, mq.ContactId, message_id, mq.Channel)

    except Exception as exc:
        print("Error processing message, rolling back", exc)
        session.rollback()
        raise
    finally:
        session.close()

async def consume():
    # Initialize both consumer and producer
    consumer = AIOKafkaConsumer(
        TOPIC_OUT, 
        TOPIC_DLQ, 
        bootstrap_servers=KAFKA_BROKERS, 
        group_id="status-updater"
    )
    producer = AIOKafkaProducer(bootstrap_servers=KAFKA_BROKERS)

    
    # Start both
    await consumer.start()
    await producer.start()
    
    try:
        async for msg in consumer:
            try:
                await process_msg(msg.value, producer)  # Pass producer to process_msg
            except Exception as exc:
                print("Failed to process outcome:", exc)
    finally:
        # Stop both
        await consumer.stop()
        await producer.stop()

if __name__ == "__main__":
    asyncio.run(consume())