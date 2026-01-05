# database.py
import os
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
from dotenv import load_dotenv

# Load env variables if .env exists
load_dotenv()

# -------------------------------
# DATABASE CONFIGURATION
# -------------------------------

# Example URLs (you can adjust to your DB)
ASYNC_DATABASE_URL = os.getenv("MESSAGE_ASYNC_DATABASE_URL")
SYNC_DATABASE_URL = os.getenv("MESSAGE_DATABASE_URL")

# -------------------------------
# ASYNC SETUP (for FastAPI)
# -------------------------------
async_engine = create_async_engine(ASYNC_DATABASE_URL, echo=False, future=True,pool_pre_ping=True,
    pool_recycle=300, )
AsyncSessionLocal = sessionmaker(
    bind=async_engine, class_=AsyncSession, expire_on_commit=False
)

async def get_async_session() -> AsyncSession:
    """Dependency for FastAPI routes."""
    async with AsyncSessionLocal() as session:
        yield session

# -------------------------------
# SYNC SETUP (for Celery)
# -------------------------------
sync_engine = create_engine(SYNC_DATABASE_URL, echo=False, future=True)
SessionLocal = sessionmaker(bind=sync_engine)

def get_sync_session():
    """Session for Celery or scripts."""
    return SessionLocal()

# -------------------------------
# BASE MODEL
# -------------------------------
Base = declarative_base()
