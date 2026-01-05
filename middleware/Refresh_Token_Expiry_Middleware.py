import base64
from datetime import datetime
import os
from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse
from sqlalchemy import select
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from api.v1.Authentication.authhelper import decode_base64_key, decrypt_token, encrypt_token
from common.exception.errors import exception_errors
from middleware.Rolebased_Middleware import get_db1
from models.saasdb_models import STPActivityLogs
 
 
encoded_key = os.getenv("ENCRYPTION_KEY")
if encoded_key is None:
    raise ValueError("ENCRYPTION_KEY environment variable is not set")
key = base64.b64decode(encoded_key)
 
class CheckRefreshTokenExpirationMiddleware(BaseHTTPMiddleware):
    INCLUDED_PATHS  = ["/api/v1/tenant/auth/refresh_token"]
 
    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint):
        if request.method == "OPTIONS":
            return await call_next(request)
 
 
        if request.url.path not in self.INCLUDED_PATHS:
            return await call_next(request)
 
        # Get the access token from the request headers
        access_token = request.headers.get("Authorization")
        if access_token and access_token.startswith("Bearer "):
            access_token = access_token[7:]  # Remove the "Bearer " prefix
            # print("from 25",access_token)
 
        try:
            if not access_token:
                return JSONResponse(status_code=401, content={"Detail": "Permission denied. Please Provide Refresh Token."})
 
            encrypted_access_token = encrypt_token(access_token, base64.b64decode(encoded_key))
            rfr_token_base64 = base64.b64encode(encrypted_access_token).decode('utf-8')
 
            # print("from 37",encrypted_access_token)
 
            with get_db1() as db1:  # Use a context manager for DB session
                print("Querying for Refresh token expiry...")
                user_logs = db1.query(STPActivityLogs.RefreshTokenExpiryDateTime).filter(STPActivityLogs.RefreshToken == rfr_token_base64).first()
 
                # Check if any record was found
                if not user_logs:
                    return JSONResponse(status_code=401, content={"Detail": "Permission denied. Please Provide Refresh Token."})
 
                expiry_time = user_logs[0]
                print("Current time:", datetime.now())
                print("Token expiry time:", expiry_time)
 
                # Check if the token has expired
                if expiry_time < datetime.now():
                    return JSONResponse(status_code=403, content={"Detail": "Refresh Token has expired.Please Login again to Continue"},headers={"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*", "Access-Control-Allow-Methods": "*"})
 
                # If the token is valid, proceed with the request
                return await call_next(request)
 
        except Exception as ex:
            exception_errors(ex)
