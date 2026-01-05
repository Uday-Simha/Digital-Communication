from contextlib import contextmanager
import os
from urllib.parse import quote
from dotenv import load_dotenv
from sqlalchemy import NullPool, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker,scoped_session
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from typing import AsyncGenerator


load_dotenv()

# Read values from the .env file
DB_HOST1 = os.getenv("DB_HOST")
DB_PORT1 = os.getenv("DB_PORT")  # Keep it as a string
DB_USER1 = os.getenv("DB_USER")
DB_PASSWORD1 = quote(os.getenv("DB_PASSWORD", ""))  # URL encode the password
DB_DATABASE1 = quote(os.getenv("DB_DATABASE", ""))  # URL encode the DB name

# Construct the DATABASE_URL
DATABASE_URL1 = f'postgresql+psycopg://{DB_USER1}:{DB_PASSWORD1}@{DB_HOST1}:{DB_PORT1}/{DB_DATABASE1}'

# Create the database engine
ENGINE_OPTIONS = {'poolclass': NullPool}
print(DATABASE_URL1)
Base = declarative_base()
engine1 = create_engine(DATABASE_URL1, **ENGINE_OPTIONS)

# enginenew = create_engine(DATABASE_URL,**ENGINE_OPTIONS,connect_args={'options': '-csearch_path=mask'})

# Base.metadata.create_all(bind=engine)
Base.metadata.create_all(bind=engine1)

# # Create a Session class for DB operations
# SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
# session = session = scoped_session(SessionLocal)

SessionLocal1 = sessionmaker(autocommit=False, autoflush=False, bind=engine1)
session1 = session = scoped_session(SessionLocal1)

# SessionLocalnew = sessionmaker(autocommit=False, autoflush=False, bind=enginenew)
# sessionnew = sessionnew = scoped_session(SessionLocalnew)

# def get_db():
#     db = SessionLocal()
#     try:
#         yield db
#     finally:
#         db.close() 

def catlog_db():
    db1 = SessionLocal1()
    try:
        yield db1
    finally:
        db1.close() 

# def get_db_new():
#     db = SessionLocalnew()
#     try:
#         yield db
#     finally:
#         db.close()

# ASYNC_DATABASE_URL = f'postgresql+asyncpg://{settings.DB_USER}:{settings.DB_PASSWORD}@{settings.DB_HOST}:{settings.DB_PORT}/{settings.DB_DATABASE}'
# ENGINE_OPTIONS = {'poolclass': NullPool}

# async_engine = create_async_engine(ASYNC_DATABASE_URL,**ENGINE_OPTIONS)
# async_session_maker = async_sessionmaker(async_engine, expire_on_commit=False)

async def get_async_session() -> AsyncGenerator[AsyncSession, None]:
    async with async_session_maker() as session:
        yield session

#

ASYNC_DATABASE_URL1 = f'postgresql+asyncpg://{DB_USER1}:{DB_PASSWORD1}@{DB_HOST1}:{DB_PORT1}/{DB_DATABASE1}'
ENGINE_OPTIONS = {'poolclass': NullPool}

async_engine = create_async_engine(ASYNC_DATABASE_URL1,**ENGINE_OPTIONS)
async_session_maker = async_sessionmaker(async_engine, expire_on_commit=False)

async def get_async_session1() -> AsyncGenerator[AsyncSession, None]:
    async with async_session_maker() as session:
        yield session

# 3rd Party
ASYNC_DATABASE_URL1 = f'postgresql+asyncpg://{DB_USER1}:{DB_PASSWORD1}@{DB_HOST1}:{DB_PORT1}/{DB_DATABASE1}'
ENGINE_OPTIONS = {'poolclass': NullPool}

engineasync = create_async_engine(ASYNC_DATABASE_URL1,**ENGINE_OPTIONS,echo=False)

AsyncSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engineasync, class_=AsyncSession)

# Dependency function to get a database session
async def get_postgres_db():
    async_db = None
    try:
        # Create a new async session
        async_db = AsyncSessionLocal()
        yield async_db
    finally:
        # Close the session after the request is finished
        if async_db:
            await async_db.close()

@contextmanager
def get_db1():
    db1 = SessionLocal1()
    try:
        yield db1
    finally:
        db1.close()