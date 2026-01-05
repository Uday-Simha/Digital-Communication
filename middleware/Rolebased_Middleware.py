import base64
from datetime import datetime
import os
from urllib.parse import quote_plus
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from api.v1.Authentication.authhelper import decrypt_token, load_encryption_key1
from common.exception.errors import exception_errors
from database.db_psql import  SessionLocal1
from fastapi_jwt_auth_md import AuthJWT
from starlette.middleware.base import BaseHTTPMiddleware
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy import NullPool
from models.saasdb_models import EndpointEntityMappings, STPDataBaseTable, STPOrganizationEnvironmentConfig
from sqlalchemy.orm import sessionmaker, scoped_session
from sqlalchemy.orm import Session
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession,async_sessionmaker
from contextlib import contextmanager
from error_handling import translate_message

from dotenv import load_dotenv


GLOBAL_LANGUAGES_MAP = {
    "LUG-01":"en",
    "LUG-02":"ar",
    "LUG-03":"zh",
    "LUG-04":"fr"    
}
load_dotenv(override=True)
 
app = FastAPI()
 
def get_db(request: Request) -> Session: # type: ignore
    db = request.state.db_connection
    try:
        yield db
    finally:
        db.close()
 
 
async def async_get_db(request: Request) -> AsyncSession: # type: ignore
    db1: AsyncSession = request.state.db_connection1
    try:
        yield db1
    finally:
        await db1.close()  # close the async session
 

# def hash_api_key(api_key: str) -> str:
#     return hashlib.sha256(api_key.encode()).hexdigest()

# def validate_api_key(db, api_key: str, product_id: str):
#     hashed_key = hash_api_key(api_key)

#     return db.query(STPApiKeys).filter(
#         STPApiKeys.ApiKeyHash == hashed_key,
#         STPApiKeys.ProductId == product_id,
#         STPApiKeys.IsActive == True
#     ).first()

def validate_api_key(api_key: str) -> bool:
    allowed_key = os.getenv("API-key")
    return api_key == allowed_key
 
@contextmanager
def get_db1():
    db1 = SessionLocal1()
    try:
        yield db1
    finally:
        db1.close()

FUNCTIONAL_ENTITY_MAP = {

}
# Modified RoleBasedMiddleware without role-based access control
class RoleBasedMiddleware(BaseHTTPMiddleware):
    EXCLUDED_PATHS = [
        "/api/v1/tenant/auth/login/",
        "/api/v1/tenant/auth/signuppassword",
        "/api/v1/tenant/auth/createtenant/",
        "/api/v1/global/countries",
        "/api/v1/tenant/auth/resetpassword",
        "/refresh", "/docs", "/openapi.json", "OPTIONS"
    ]

    async def dispatch(self, request: Request, call_next):

        if request.method == "OPTIONS":
            return await call_next(request)

        if request.url.path in self.EXCLUDED_PATHS:
            return await call_next(request)

        try:
            product_id = os.getenv("ProductId")

            # ✅ 1. READ API KEY
            api_key = request.headers.get("API-key")
            OrgId = request.headers.get("OrganizationId")

            if api_key:
                # ✅ API KEY FLOW
                with get_db1() as db1:
                    api_key_record = validate_api_key(api_key)

                    if not api_key_record:
                        return JSONResponse(
                            status_code=401,
                            content={"detail": "Invalid API Key"}
                        )

                    request.state.api_key_auth = True
                    current_organization_id = int(OrgId)

            else:
                # ✅ JWT FLOW
                Authorize = AuthJWT(request)
                try:
                    Authorize.jwt_required()
                except Exception:
                    return JSONResponse(
                        status_code=401,
                        content={"detail": "Permission denied. Please provide Bearer Token"}
                    )

                raw_jwt = Authorize.get_raw_jwt()
                current_organization_id = raw_jwt.get("OrganizationId")
                request.state.api_key_auth = False

            # ✅ COMMON DB RESOLUTION (for BOTH flows)
            with get_db1() as db1:
                print("OrganizationId",current_organization_id,product_id)
                org_env_config = db1.query(
                    STPOrganizationEnvironmentConfig.DataBaseId
                ).filter(
                    STPOrganizationEnvironmentConfig.OrganizationId == current_organization_id,
                    STPOrganizationEnvironmentConfig.ProductId == product_id
                ).first()

                print("jmo",org_env_config)

                if not org_env_config:
                    return JSONResponse(
                        status_code=404,
                        content={"detail": "No environment config found"}
                    )

                database_id = org_env_config[0]

                organization_connection = db1.query(STPDataBaseTable).filter(
                    STPDataBaseTable.DataBaseId == database_id
                ).first()

                if not organization_connection:
                    return JSONResponse(
                        status_code=404,
                        content={"detail": "No database connection found"}
                    )

                # 🔓 decrypt DB credentials
                key = load_encryption_key1()
                db_info = organization_connection.__dict__.copy()

                for field in {"DatabaseServer", "DatabaseName", "UserName", "Password"}:
                    if db_info.get(field):
                        encrypted_bytes = base64.b64decode(db_info[field])
                        db_info[field] = decrypt_token(encrypted_bytes, key)

            # ✅ SYNC SESSION
            DATABASE_URL = (
                f"postgresql+psycopg://{db_info['UserName']}:"
                f"{quote_plus(db_info['Password'])}"
                f"@{db_info['DatabaseServer']}:{db_info['Port']}/{db_info['DatabaseName']}"
            )

            engine = create_engine(DATABASE_URL)
            SessionLocal = scoped_session(sessionmaker(bind=engine))
            request.state.db_connection = SessionLocal()

            # ✅ ASYNC SESSION
            DATABASE_URL_ASYNC = DATABASE_URL.replace(
                "postgresql+psycopg", "postgresql+asyncpg"
            )

            async_engine = create_async_engine(DATABASE_URL_ASYNC, poolclass=NullPool)
            async_session_maker = async_sessionmaker(async_engine, expire_on_commit=False)

            async with async_session_maker() as async_session:
                request.state.db_connection1 = async_session

        except Exception as ex:
            exception_errors(ex)

        # continue request lifecycle
        response = await call_next(request)
        return response
