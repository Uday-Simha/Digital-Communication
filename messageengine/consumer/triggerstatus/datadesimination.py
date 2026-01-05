import base64
import binascii
from datetime import datetime
import os
import traceback
 
from sqlalchemy import NullPool, select, update
from urllib.parse import quote, quote_plus
from models.saasdb_models import STPDataBaseTable, STPOrganizationEnvironmentConfig, STPTenant
from dotenv import load_dotenv
from sqlalchemy import NullPool, create_engine
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.ext.asyncio import AsyncSession ,async_sessionmaker
from sqlalchemy.orm import sessionmaker
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import padding
from cryptography.hazmat.backends import default_backend
from models.digidelight_transaction_models import MessageQueue
from aiokafka import AIOKafkaConsumer
import orjson
import asyncio

import logging
import warnings
from sqlalchemy.exc import SAWarning

logging.basicConfig(level=logging.INFO)
for noisy in ["hpack", "h2", "httpx", "urllib3", "msal", "passlib", "authority"]:
    logging.getLogger(noisy).setLevel(logging.WARNING)
 
warnings.filterwarnings("ignore", category=SAWarning)

LOG = logging.getLogger("datadesimination")
KAFKA_BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP", "redpanda:9092")
TOPIC_UPDATE_MSGID = "msg.dispatch.update_messageid"
GROUP_ID = "datadesimination-updater" 
load_dotenv(override=True)
 
# Read values from the .env file
DB_HOST1 = os.getenv("POSTGRES_SERVER")
DB_PORT1 = os.getenv("POSTGRES_PORT")  
DB_USER1 = os.getenv("POSTGRES_USER")
DB_PASSWORD1 = quote(os.getenv("POSTGRES_PASSWORD", ""))
DB_DATABASE1 = quote(os.getenv("POSTGRES_DB", ""))
ASYNC_DATABASE_URL1 = f'postgresql+asyncpg://{DB_USER1}:{DB_PASSWORD1}@{DB_HOST1}:{DB_PORT1}/{DB_DATABASE1}'
ENGINE_OPTIONS = {'poolclass': NullPool}
 
engineasync = create_async_engine(ASYNC_DATABASE_URL1,**ENGINE_OPTIONS,echo=False)
 
AsyncSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engineasync, class_=AsyncSession)

def decrypt_token(encrypted_token: bytes, key: bytes) -> str:
    iv = encrypted_token[:16]
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    decryptor = cipher.decryptor()
    decrypted_padded_token = decryptor.update(encrypted_token[16:]) + decryptor.finalize()
    unpadder = padding.PKCS7(128).unpadder()
    token = unpadder.update(decrypted_padded_token) + unpadder.finalize()
    return token.decode()

# Dependency function to get a database session
async def get_postgres_db():
    async_db = None
    try:
        # Create a new async session
        async_db = AsyncSessionLocal()
        yield async_db
    finally:
        pass
        # Close the session after the request is finished
        if async_db:
            await async_db.close()
def load_encryption_key1():
    encoded_key = os.getenv("ENCRYPTION_KEY_DATABASE")
    if not encoded_key:
        raise ValueError("ENCRYPTION_KEY environment variable is not set")
 
    try:
        # First try base64
        key = base64.b64decode(encoded_key)
        if len(key) not in [16, 24, 32]:  # AES valid key lengths
            raise ValueError("Base64-decoded key length is invalid")
        return key
    except (binascii.Error, ValueError):
        try:
            # Then try hex
            key = bytes.fromhex(encoded_key)
            if len(key) not in [16, 24, 32]:
                raise ValueError("Hex-decoded key length is invalid")
            return key
        except ValueError:
            raise ValueError("ENCRYPTION_KEY is neither valid base64 nor hex")
 

async def update_message_id_for_contact(
    org_id: int,
    campaign_id: int,
    contact_id: int,
    new_message_id: str,
    channel_name: str,
):
    """
    Resolve tenant DB for given org_id (Product = DigiDelight),
    connect, and update MessageId in MessageQueue for specific contact in a campaign.
    """
 
    try:
        # SaaS DB connection
        async for saas_db in get_postgres_db():
            break
 
        # Fetch DigiDelight environment for this org
        result = await saas_db.execute(
            select(STPOrganizationEnvironmentConfig, STPTenant)
            .join(
                STPTenant,
                STPOrganizationEnvironmentConfig.OrganizationId == STPTenant.TenantId
            )
            .filter(
                STPOrganizationEnvironmentConfig.OrganizationId == org_id,
                STPOrganizationEnvironmentConfig.ProductId == "DigiDelight",
            )
        )
 
        env_row_data = result.first()
        if not env_row_data:
            print(f"[Org {org_id}] No DigiDelight environment found")
            return False
 
        env_row, tenant = env_row_data
 
        # Fetch DB credentials
        db_row = (
            await saas_db.execute(
                select(STPDataBaseTable).where(
                    STPDataBaseTable.DataBaseId == env_row.DataBaseId
                )
            )
        ).scalars().first()
 
        if not db_row:
            print(f"[Org {org_id}] DB details missing")
            return False
 
        # Decrypt credentials
        key = load_encryption_key1()
        decrypted = {}
 
        for field in ["DatabaseServer", "DatabaseName", "UserName", "Password"]:
            decrypted[field] = decrypt_token(
                base64.b64decode(getattr(db_row, field)),
                key
            )
 
        # Build DSN
        url = (
            f"postgresql+asyncpg://{decrypted['UserName']}:{quote_plus(decrypted['Password'])}"
            f"@{decrypted['DatabaseServer']}:{db_row.Port}/{decrypted['DatabaseName']}"
        )
 
        engine = create_async_engine(url, echo=False, future=True)
        SessionLocal = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)
 
        # Update MessageQueue
        async with SessionLocal() as tenant_session:
            stmt = (
                update(MessageQueue)
                .where(
                    MessageQueue.OrganizationId == org_id,
                    MessageQueue.CampaignId == campaign_id,
                    MessageQueue.ContactId == contact_id,
                    MessageQueue.Channel == channel_name,
                )
                .values(
                    DISMessageId=new_message_id,
                    Status="Delivered",
                    ModifiedDatetime=datetime.utcnow()
                )
            )
 
            result = await tenant_session.execute(stmt)
            await tenant_session.commit()
 
            print(
                f"[Org {org_id}] Updated MessageId for Campaign {campaign_id}, Contact {contact_id}. CHANNEL={channel_name}. "
                f"Rows affected: {result.rowcount}"
            )
 
            return True
 
    except Exception as ex:
        print(f"[Org {org_id}] Error updating message id: {ex}")
        traceback.print_exc()
        return False

async def consume_update_events():
    consumer = AIOKafkaConsumer(
        TOPIC_UPDATE_MSGID,
        bootstrap_servers=KAFKA_BOOTSTRAP,
        group_id=GROUP_ID,
        value_deserializer=orjson.loads,
        enable_auto_commit=True
    )
    await consumer.start()
    try:
        async for msg in consumer:
            try:
                payload = msg.value
                LOG.info("Got update event: %s", payload)
                org_id = int(payload.get("organization_id"))
                campaign_id = int(payload.get("campaign_id"))
                contact_id = int(payload.get("contact_id"))
                new_message_id = payload.get("new_message_id")
                channel = payload.get("channel")
                # call existing tenant updater (async)
                await update_message_id_for_contact(org_id, campaign_id, contact_id, new_message_id, channel)
            except Exception as e:
                LOG.exception("Failed processing update event: %s", e)
    finally:
        await consumer.stop()

if __name__ == "__main__":
    # run consumer: python3 -m datadesimination  (or python datadesimination.py)
    asyncio.run(consume_update_events())