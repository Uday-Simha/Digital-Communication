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
 
class CheckTokenExpirationMiddleware(BaseHTTPMiddleware):
    EXCLUDED_PATHS = [
    "/api/v1/tenant/auth/login/",
    "/api/v1/tenant/auth/signuppassword",
    "/api/v1/tenant/auth/createtenant/",
    "/api/v1/global/countries",
    "/api/v1/tenant/auth/resetpassword",
    "/api/v1/masters/channels/messagequeue/",
    "/refresh", "/docs", "/openapi.json", "OPTIONS"
    ]
 
    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint):
        if request.method == "OPTIONS":
            return await call_next(request)
        
        api_key = request.headers.get("API-key")
        if api_key:
            return await call_next(request)
        if request.url.path in self.EXCLUDED_PATHS:
            return await call_next(request)
 
        # Get the access token from the request headers
        access_token = request.headers.get("Authorization")
        if access_token and access_token.startswith("Bearer"):
            access_token = access_token[7:]  # Remove the "Bearer " prefix
            # print("from 25",access_token)
 
        try:
            if not access_token:
                return JSONResponse(status_code=401, content={"Detail": "Permission denied. Please Provide Bearer Token."})
 
            encrypted_access_token = encrypt_token(access_token, base64.b64decode(encoded_key))
            jwt_token_base64 = base64.b64encode(encrypted_access_token).decode('utf-8')
 
            # print("from 32",encrypted_access_token)
            # Get the user log from the database
 
            with get_db1() as db1:  # Use a context manager for DB session
                print("Querying for token expiry...")
                user_logs = db1.query(STPActivityLogs.TokenExpiryDateTime).filter(STPActivityLogs.JWTToken == jwt_token_base64).first()
 
                # Check if any record was found
                if not user_logs:
                    return JSONResponse(status_code=401, content={"Detail": "Permission denied. Please Provide Bearer Token."})
 
                expiry_time = user_logs[0]
                print("Current time:", datetime.now())
                print("Token expiry time:", expiry_time)
 
                # Check if the token has expired
                if expiry_time < datetime.now():
                    return JSONResponse(status_code=481, content={"Detail": "Access Token has expired. Please provide Refresh Token to get a new Access Token."},headers={"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*", "Access-Control-Allow-Methods": "*"})
 
                # If the token is valid, proceed with the request
                return await call_next(request)
 
        except Exception as ex:
            exception_errors(ex)


