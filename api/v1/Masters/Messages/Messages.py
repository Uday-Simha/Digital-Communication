from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import json
import os
import smtplib
from typing import Annotated, List, Optional
from dotenv import load_dotenv
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse
from fastapi_jwt_auth_md import AuthJWT
from pydantic import BaseModel
from requests import Session
import requests
from sqlalchemy import select
from api.v1.Authentication.authhelper import authorize_endpoint
from common.crud_helpers import FilterParams, create_record, deactivate_record, fetch_records, update_record
from common.exception.errors import CreationRecord, NotFoundError
from common.locking import lock_and_add_key, release_lock
from error_handling import handle_exception, translate_message
from middleware.Rolebased_Middleware import GLOBAL_LANGUAGES_MAP, get_db
from models.transaction_models import SYSMessageLogs
from multipleobjectfilter.filtrationdata import get_filtered_data
from schemas.provider import ProviderConnectionSettingsCreate, ProviderConnectionSettingsUpdate, ProvidersCreate,ProvidersUpdate
import base64
from typing import List
from twilio.rest import Client
from io import BytesIO
import httpx
import urllib.parse
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail
from typing import List
from email.message import EmailMessage
import smtplib
import os
load_dotenv(override=True)

messagerouter = APIRouter()



@messagerouter.get("/messages")
def provider(request: Request,
              filter_query: Annotated[FilterParams, Query()],
              Authorize: AuthJWT = Depends(),
              db:Session=Depends(get_db)
              ):  # type: ignore
    """
    TableName:`SYSMessageLogs`
    API endpoint to fetch organization data based on user access and filter parameters.
 
    Args:
        request (Request): The HTTP request object containing headers and other metadata.
        filter_query (FilterParams): Query parameters used for filtering the data.
        Authorize (AuthJWT): Dependency for handling JWT-based authorization.
        db (Session): Database session dependency used to interact with the database.
 
    Returns:
        JSON response: Filtered organization data or an error message in case of failure.
    """
 
    try:
        # Authorize the user and extract UserId, OrganizationId, and Id from the JWT token.
        
        current_user_id, current_organization_id, language = authorize_endpoint(request,
            Authorize, include_usersettings=True
        )
        preferred_language = GLOBAL_LANGUAGES_MAP.get(language, "en")
   
        # Extract the session ID from the request headers.
        sessionid = request.headers.get('DigiSessionID')
        print("sessionid", sessionid)
       
        # Utility function to lock and add a key in the specified table based on organization and user context.
        
        lock_and_add_key(
            table_name=filter_query.screen_name,
            organization_id=current_organization_id,
            user_id=current_user_id,
            sessionid=sessionid,
            lock_id=filter_query.lock_id
        )

       
        # If the sort_by filter is not provided, default to sorting by RecId and OrganizationId.
        if filter_query.sort_by is None:
            filter_query.sort_by = "RecId"
            filter_query.sort_by = filter_query.sort_by.split(",") if filter_query.sort_by else None
           
        # Fetch filtered organization data based on the current organizationId.
        users = get_filtered_data(
            db=db,
            model=SYSMessageLogs,
            **filter_query.model_dump(exclude={"lock_id", "screen_name"})
        )
        
        # Return the fetcheduser data
        return users
   
    except Exception as ex:
        print("129", str(ex))
        errors,statuscode = handle_exception(ex,preferred_language)
        raise HTTPException(status_code=statuscode, detail={"message": errors})
    
