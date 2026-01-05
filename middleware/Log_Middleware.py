from datetime import datetime, timezone
from fastapi import APIRouter, Request
from fastapi_jwt_auth_md import AuthJWT
from sqlalchemy import create_engine, NullPool
from sqlalchemy.orm import sessionmaker, scoped_session
from sqlalchemy.ext.declarative import declarative_base
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from common.dates import make_naive
from common.exception.errors import exception_errors
from models.saasdb_models import RateLimitLogs
from contextlib import contextmanager
from database.db_psql import SessionLocal1

 
# Context manager to handle session lifecycle
@contextmanager
def catlog_db():
    db1 = SessionLocal1()
    try:
        yield db1
    finally:
        db1.close()
 
logrouter = APIRouter()
 
class LogAPIMiddleware(BaseHTTPMiddleware):
    def __init__(self, app):
        super().__init__(app)
 
    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint):
        try:
            # Check if a valid JWT token is provided in the request headers
            Authorize = AuthJWT(request)
            try:
                Authorize.jwt_required()
            except Exception:
                # If JWT validation fails, proceed with the next middleware/endpoint
                return await call_next(request)
 
            # Extracting UserId, OrganizationId from the JWT Token
            user_id = Authorize.get_jwt_subject()
            raw_jwt = Authorize.get_raw_jwt()
            org_id = raw_jwt.get("OrganizationId")
            http_method = request.method
            api_route = request.url.path + http_method
            test_datetime = datetime.now()
            gmt_current_time = datetime.now(timezone.utc)
            current_time = make_naive(gmt_current_time)
            print("from 50",current_time)
            if user_id and org_id and api_route:
                # Use the context manager to obtain a database session
                with catlog_db() as db1:
                    log_entry = RateLimitLogs(UserId=user_id, OrganizationId=org_id, APIRoute=api_route,DateTime = current_time)
                    db1.add(log_entry)
                    db1.commit()
 
                # Call the next middleware or endpoint
                response = await call_next(request)
                return response
 
        except Exception as ex:
            exception_errors(ex)