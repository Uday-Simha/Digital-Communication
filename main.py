import json
import os
from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from api.routers.v1_routers import v1_router
# from fastapi_idempotent import IdempotentMiddleWare
import asyncio
import logging
from fastapi.middleware.cors import CORSMiddleware

# Configure logging
import warnings

from middleware.Access_Middleware import AccessMiddleware
from middleware.Access_Token_Expiry_Middleware import CheckTokenExpirationMiddleware
from middleware.Refresh_Token_Expiry_Middleware import CheckRefreshTokenExpirationMiddleware
from middleware.Rolebased_Middleware import RoleBasedMiddleware
# from messageengine.webhook.producer.email_webhookrouter import webhook_router, start_producer, stop_producer
# from messageengine.webhook.producer.whatsapp_webhookrouter import whatsapp_webhook_router
 
warnings.filterwarnings("ignore")


app = FastAPI()
load_dotenv()
API_V1_STR = os.getenv("API_V1_STR")




origins = [
    # "http://localhost",
    # "http://localhost:8000",
    # "http://192.168.11.77:8000",  
    # "https://example.com",
    # "https://example.com:8000",
    "*"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True, 
    allow_methods=["*"],
    allow_headers=["*"],
)




#Mounting Static Files
app.mount("/static", StaticFiles(directory="static"), name="static")

user_middlewares = [
    AccessMiddleware,   
    # LogAPIMiddleware,
    # RateLimitMiddleware,
    RoleBasedMiddleware,
    CheckTokenExpirationMiddleware,
    # CheckRefreshTokenExpirationMiddleware,
    # RetryMiddleware,
 ]

# Apply Middleware
for middleware in user_middlewares:
    app.add_middleware(middleware)

#Include Routers
app.include_router(v1_router,prefix=API_V1_STR)
# app.include_router(webhook_router,prefix=API_V1_STR)
# app.include_router(whatsapp_webhook_router,prefix=API_V1_STR)

