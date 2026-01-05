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
from models.transaction_models import STPOrgProviderConnectionSettingsHeader, STPOrgProviderConnectionSettingsLines, STPProvider, STPProviderConnectionSettings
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

providersrouter = APIRouter()



@providersrouter.get("/provider")
def provider(request: Request,
              filter_query: Annotated[FilterParams, Query()],
              Authorize: AuthJWT = Depends(),
              db:Session=Depends(get_db)
              ):  # type: ignore
    """
    TableName:`STPProvider`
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
            model=STPProvider,
            **filter_query.model_dump(exclude={"lock_id", "screen_name"})
        )
        
        # Return the fetcheduser data
        return users
   
    except Exception as ex:
        print("129", str(ex))
        errors,statuscode = handle_exception(ex,preferred_language)
        raise HTTPException(status_code=statuscode, detail={"message": errors})
    


@providersrouter.post("/provider")
def provider(Provider:ProvidersCreate, 
             request:Request,
             db: Session = Depends(get_db),
             Authorize: AuthJWT = Depends()): # type: ignore
    try:
        # Authorize and Extract UserId, OrganizationId and  from JWT token
        current_user_id, current_organization_id, language = authorize_endpoint(request,
            Authorize, include_usersettings=True
        )
        preferred_language = GLOBAL_LANGUAGES_MAP.get(language, "en")

        # Create an instance of the SQLAlchemy ORM model class using data from OrgLogos
        create_record(db=db, model_class = STPProvider, current_user_id = current_user_id,data = Provider.model_dump(exclude_unset=True))         
        
        # Commit the transaction
        db.commit()

        # Safe formatting of OrgId in the success message
        success_message = ("Provider's created Successfully")
        translated_message = translate_message(success_message, preferred_language)
        return JSONResponse(status_code=CreationRecord.code,content={"detail": {"message": translated_message}})

    except Exception as ex:
        errors,statuscode = handle_exception(ex,preferred_language)
        raise HTTPException(status_code=statuscode, detail={"message": errors})


@providersrouter.put("/provider")
def provider(request:Request,
                  provider: ProvidersUpdate, 
                  screen_name: str = Query(default='',description="Provide  Screen name  for locing record"),
                  RecId: int = Query(..., description="Provide RecId to update the organization"),
                  db: Session = Depends(get_db),
                  Authorize: AuthJWT = Depends()): # type: ignore
    try:
        # Authorize and Extract UserId, OrganizationId and  from JWT token
        current_user_id, current_organization_id, language = authorize_endpoint(request,
            Authorize, include_usersettings=True
        )
        preferred_language = GLOBAL_LANGUAGES_MAP.get(language, "en")

        existing_provider = fetch_records(db,STPProvider, RecId=RecId)

        if existing_provider is None:
            error_message = ("provider with RecId {RecId} Not found").format(RecId=RecId)
            raise HTTPException(status_code=NotFoundError.code, detail=error_message)

        # Extract sessionid from headers
        sessionid = request.headers.get('DigiSessionID')
        print("sessionid", sessionid)

        lock_and_add_key(table_name=screen_name, organization_id = current_organization_id,user_id = current_user_id, sessionid = sessionid, lock_id = RecId)
        org = update_record(model_instance=existing_provider[0],
                         data = provider.model_dump(exclude_unset=True),
                    )
        db.commit()
        release_lock(table_name = screen_name, organization_id=current_organization_id, lock_id = RecId, sessionid = sessionid)

        success_message = (f"Provider is updated Successfully")
        translated_message = translate_message(success_message, preferred_language)
        return JSONResponse(status_code=280,content={"detail": {"message": translated_message}})
   
    
    except Exception as ex:
        errors,statuscode = handle_exception(ex,preferred_language)
        raise HTTPException(status_code=statuscode, detail={"message": errors})


@providersrouter.delete("/provider")
def provider(RecId: int = Query(..., description="Provide RecId to delete the Org Logo"), 
             db: Session = Depends(get_db), 
             Authorize: AuthJWT = Depends()): # type: ignore
    try:
        # Authorize and Extract UserId, OrganizationId and  from JWT token
        current_user_id, current_organization_id, language = authorize_endpoint(request,
            Authorize, include_usersettings=True
        )
        preferred_language = GLOBAL_LANGUAGES_MAP.get(language, "en")

        # Update the IsActive field to False
        deactivate_record(model=STPProvider, recid=RecId,user_id=current_user_id,db=db)
        db.commit()
        
        success_message = (f"Provider has been marked inactive.")
        translated_message = translate_message(success_message, preferred_language)
        return JSONResponse(status_code=204,content={"detail": {"message": translated_message}})

    except Exception as ex:
        errors,statuscode = handle_exception(ex,preferred_language)
        raise HTTPException(status_code=statuscode, detail={"message": errors})
    

providerconfigrouter = APIRouter()
@providerconfigrouter.get("/providerconfig")
def providerconfig(request: Request,
                   filter_query: Annotated[FilterParams, Query()],
                   Authorize: AuthJWT = Depends(),
                   db: Session = Depends(get_db)):  # type: ignore
    """
    TableName:`STPProviderConnectionSettings`
    API endpoint to fetch organization data based on user access and filter parameters.
    """
    try:
        # Authorize user
        current_user_id, current_organization_id, language = authorize_endpoint(request,
            Authorize, include_usersettings=True
        )
        preferred_language = GLOBAL_LANGUAGES_MAP.get(language, "en")

        # Extract session ID
        sessionid = request.headers.get('DigiSessionID')
        print("sessionid", sessionid)

        # Lock and add key
        lock_and_add_key(
            table_name=filter_query.screen_name,
            organization_id=current_organization_id,
            user_id=current_user_id,
            sessionid=sessionid,
            lock_id=filter_query.lock_id
        )

        # Default sort
        if filter_query.sort_by is None:
            filter_query.sort_by = "RecId"
            filter_query.sort_by = filter_query.sort_by.split(",") if filter_query.sort_by else None

        # Fetch filtered data
        provider = get_filtered_data(
            db=db,
            model=STPProviderConnectionSettings,
            **filter_query.model_dump(exclude={"lock_id", "screen_name"})
        )

        # Convert SQLAlchemy models to JSON-serializable dicts
        provider_data = jsonable_encoder(provider)

        # Fetch WebHookSupport from STPProvider table for each provider
        for pro in provider_data:
            provider_record = db.query(STPProvider).filter(
                STPProvider.ProviderId == pro["ProviderId"]
            ).first()
            
            # Add WebHookSupport field to the response
            pro["WebHookSupport"] = provider_record.WebHookSupport if provider_record else None
            pro["WebHookURL"] = ""  # keep APIKey/WebHookURL if needed

        # Return response
        return JSONResponse(content=provider_data)

    except Exception as ex:
        print("129", str(ex))
        errors, statuscode = handle_exception(ex, preferred_language)
        raise HTTPException(status_code=statuscode, detail={"message": errors})


@providerconfigrouter.post("/providerconfig")
def providerconfig(Provider:ProviderConnectionSettingsCreate, 
             db: Session = Depends(get_db),
             Authorize: AuthJWT = Depends()): # type: ignore
    try:
      
        # Authorize and Extract UserId, OrganizationId and  from JWT token
        current_user_id, current_organization_id, language = authorize_endpoint(request,
            Authorize, include_usersettings=True
        )
        preferred_language = GLOBAL_LANGUAGES_MAP.get(language, "en")
        
        # Create an instance of the SQLAlchemy ORM model class using data from OrgLogos
        create_record(db=db, model_class = STPProviderConnectionSettings, current_user_id = current_user_id,data = Provider.model_dump(exclude_unset=True))         
   
        # Commit the transaction
        db.commit()

        # Safe formatting of OrgId in the success message
        success_message = ("ProviderConnectionSettings's created Successfully")
        translated_message = translate_message(success_message, preferred_language)
        return JSONResponse(status_code=CreationRecord.code,content={"detail": {"message": translated_message}})

    except Exception as ex:
        print(str(ex))
        errors,statuscode = handle_exception(ex,preferred_language)
        raise HTTPException(status_code=statuscode, detail={"message": errors})


@providerconfigrouter.put("/providerconfig")
def providerconfig(request:Request,
                  provider: ProviderConnectionSettingsUpdate, 
                  screen_name: str = Query(default='',description="Provide  Screen name  for locing record"),
                  RecId: int = Query(..., description="Provide RecId to update the organization"),
                  db: Session = Depends(get_db),
                  Authorize: AuthJWT = Depends()): # type: ignore
    try:
        # Authorize and Extract UserId, OrganizationId and  from JWT token

        current_user_id, current_organization_id, language = authorize_endpoint(request,
            Authorize, include_usersettings=True
        )
        preferred_language = GLOBAL_LANGUAGES_MAP.get(language, "en")

        existing_provider = fetch_records(db,STPProviderConnectionSettings, RecId=RecId)

        if existing_provider is None:
            error_message = ("ProviderConnectionSettings with RecId {RecId} Not found").format(RecId=RecId)
            raise HTTPException(status_code=NotFoundError.code, detail=error_message)

        # Extract sessionid from headers
        sessionid = request.headers.get('DigiSessionID')
        print("sessionid", sessionid)

        lock_and_add_key(table_name=screen_name, organization_id = current_organization_id,user_id = current_user_id, sessionid = sessionid, lock_id = RecId)
        org = update_record(model_instance=existing_provider[0],
                         data = provider.model_dump(exclude_unset=True),
                    )
        db.commit()
        release_lock(table_name = screen_name, organization_id=current_organization_id, lock_id = RecId, sessionid = sessionid)

        success_message = (f"ProviderConnectionSettings is updated Successfully")
        translated_message = translate_message(success_message, preferred_language)
        return JSONResponse(status_code=280,content={"detail": {"message": translated_message}})
   
    
    except Exception as ex:
        errors,statuscode = handle_exception(ex,preferred_language)
        raise HTTPException(status_code=statuscode, detail={"message": errors})


@providerconfigrouter.delete("/providerconfig")
def providerconfig(RecId: int = Query(..., description="Provide RecId to delete the Org Logo"), 
             db: Session = Depends(get_db), 
             Authorize: AuthJWT = Depends()): # type: ignore
    try:
        # Authorize and Extract UserId, OrganizationId and  from JWT token
        current_user_id, current_organization_id, language = authorize_endpoint(request,
            Authorize, include_usersettings=True
        )
        preferred_language = GLOBAL_LANGUAGES_MAP.get(language, "en")

        # Update the IsActive field to False
        deactivate_record(model=STPProviderConnectionSettings, recid=RecId,user_id=current_user_id,db=db)
        db.commit()
        
        success_message = (f"ProviderConnectionSettings has been marked inactive.")
        translated_message = translate_message(success_message, preferred_language)
        return JSONResponse(status_code=204,content={"detail": {"message": translated_message}})

    except Exception as ex:
        errors,statuscode = handle_exception(ex,preferred_language)
        raise HTTPException(status_code=statuscode, detail={"message": errors})
    







################################################################################################################################################################

# Request body
class Body(BaseModel):
    HeaderId: Optional[int] = None
    UserName:  Optional[str] = None     
    Email:  Optional[str] = None 
    media_base64:  Optional[bytes] = None 
    media_type:Optional[str] = None 
    message_text: Optional[str] = None 
    button_url: Optional[str] = None 
    button_text: Optional[str] = None 
    caption :Optional[str] = None 
    content :Optional[str] = None 
    phone_numbers: Optional[List[str]] = None  


providerconfigtriggerrouter = APIRouter()



def send_email(to: str, subject: str, body: str, sender: str, sender_name: str, api_key: str = None):
    """
    Sends an email using Brevo (Sendinblue) SMTP API.
    
    Args:
        to: Recipient email
        subject: Email subject
        body: Email body (plain text)
        sender: Sender email
        sender_name: Sender display name
        api_key: Brevo API key (optional, if None, fetch from env)
    Returns:
        message_id: Brevo message ID
    """


    payload = {
        "sender": {"name": sender_name, "email": sender},
        "to": [{"email": to}],
        "subject": subject,
        "textContent": body
    }

    headers = {
        "accept": "application/json",
        "api-key": api_key,
        "content-type": "application/json"
    }

    response = requests.post("https://api.brevo.com/v3/smtp/email", json=payload, headers=headers)
    try:
        message_info = response.json()
        message_id = message_info.get("messageId")
    except json.JSONDecodeError:
        message_id = None

    if response.status_code != 201:
        raise HTTPException(status_code=response.status_code, detail=response.text)

    print(f"Email sent successfully: {message_id}")
    return message_id


def send_email_smtp(
    to: str,
    subject: str,
    body: str,
    sender: str,
    sender_name: str,
    smtp_host: str = None,
    smtp_port: int = 587,
    smtp_user: str = None,
    smtp_pass: str = None,
    use_tls: bool = True
):
    """
    Send an email using a custom SMTP server (e.g., Gmail, Outlook).

    Args:
        to: Recipient email
        subject: Email subject
        body: Email body (plain text)
        sender: Sender email
        sender_name: Sender display name
        smtp_host: SMTP server host (e.g., smtp.gmail.com)
        smtp_port: SMTP port (587 for TLS, 465 for SSL)
        smtp_user: SMTP username (email address)
        smtp_pass: SMTP password or app password
        use_tls: Whether to use TLS (True for Gmail/Outlook)
    """


    # Construct message
    msg = MIMEMultipart()
    msg["From"] = f"{sender_name} <{sender}>"
    msg["To"] = to
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))

    try:
        if smtp_port == 465:  # SSL
            server = smtplib.SMTP_SSL(smtp_host, smtp_port)
        else:  # TLS
            server = smtplib.SMTP(smtp_host, smtp_port)
            if use_tls:
                server.starttls()

        server.login(smtp_user, smtp_pass)
        server.sendmail(sender, [to], msg.as_string())
        server.quit()

        print(f"✅ Email sent successfully via SMTP ({smtp_host}) to {to}")
        return True
    except Exception as e:
        print(f"❌ Failed to send email via SMTP: {e}")
        return False






def send_sms_twilio(to: str, message: str, config_map: dict):
    account_sid = config_map.get("ACCOUNT_SID")
    auth_token = config_map.get("AUTH_TOKEN")
    from_number = config_map.get("FROM_NUMBER")
    print("",from_number)

    if not account_sid or not auth_token or not from_number:
        raise ValueError("Twilio SMS config missing")

    client = Client(account_sid, auth_token)
    sms = client.messages.create(
        body=message,
        from_=from_number,
        to=to
    )
    return sms.sid


@providerconfigtriggerrouter.post("/triggerprovider2")
async def trigger_provider_sms(
    body: Body,
    request:Request,
    db: Session = Depends(get_db),
    Authorize: AuthJWT = Depends()
):
    # ✅ Authorization
    current_user_id, current_org_id, language = authorize_endpoint(request,
        Authorize, include_usersettings=True
    )
    preferred_language = GLOBAL_LANGUAGES_MAP.get(language, "en")

    # ✅ Fetch header
    header = (
        db.query(STPOrgProviderConnectionSettingsHeader)
        .filter(
            STPOrgProviderConnectionSettingsHeader.RecId == body.HeaderId,
            STPOrgProviderConnectionSettingsHeader.OrganizationId == current_org_id,
            STPOrgProviderConnectionSettingsHeader.IsActive == True
        )
        .first()
    )
    if not header:
        raise HTTPException(status_code=404, detail="Header not found")

    # ✅ Fetch lines (sender config)
    lines = (
        db.query(STPOrgProviderConnectionSettingsLines)
        .filter(
            STPOrgProviderConnectionSettingsLines.OrgProviderConnectionSettingsHeaderRefRecId == body.HeaderId,
            STPOrgProviderConnectionSettingsLines.OrganizationId == current_org_id,
            STPOrgProviderConnectionSettingsLines.IsActive == True
        )
        .all()
    )
    config_map = {line.Key: line.Value for line in lines}

    # ✅ Recipients
    recipient_numbers = body.phone_numbers
    if not recipient_numbers:
        raise HTTPException(status_code=400, detail="Recipient phone number(s) not provided")

    # ✅ Build message
    message_text = f"Hi {body.UserName}, this is a test SMS from Digi Notifications."

    sids = []
    for number in recipient_numbers:
        try:
            sid = send_sms_twilio(
                to=number,
                message=message_text,
                config_map=config_map
            )
            sids.append({"to": number, "sid": sid})
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to send SMS to {number}: {e}")

    success_message = f"SMS sent successfully to {len(sids)} recipient(s)"
    translated_message = translate_message(success_message, preferred_language)

    return JSONResponse(
        status_code=201,
        content={
            "detail": {
                "message": translated_message,
                "using_header": body.HeaderId,
                "config_used": config_map,
                "results": sids
            }
        }
    )

 


#########################################################################################################################################################################



def get_wati_credentials(organization_id: int,RecId:int , db: Session):
    # Fetch all active key-value pairs for this org
    rows = db.execute(
        select(
            STPOrgProviderConnectionSettingsLines.Key,
            STPOrgProviderConnectionSettingsLines.Value
        ).filter(
            STPOrgProviderConnectionSettingsLines.OrganizationId == organization_id,
            STPOrgProviderConnectionSettingsLines.OrgProviderConnectionSettingsHeaderRefRecId == RecId,
            STPOrgProviderConnectionSettingsLines.IsActive == True
        )
    ).all()

    if not rows:
        raise HTTPException(status_code=404, detail="WATI configuration not found")

    # Convert to dictionary
    provider_details = {row.Key: row.Value for row in rows}

    api_key = provider_details.get("API_KEY")
    phone_no = provider_details.get("PhoneNo")
    tenant_id = provider_details.get("TenantId")

    if not all([api_key, phone_no, tenant_id]):
        raise HTTPException(
            status_code=400,
            detail="Incomplete WhatsApp credentials in provider details"
        )

    return {
        "api_key": api_key.strip(),
        "phone_no": phone_no.strip(),
        "tenant_id": tenant_id.strip()
    }
###########################################################################################################################################################

async def send_wati_message_and_file(
    credentials: dict,
    organization_id: int,
    RecId: int,
    db: Session,
    phone_numbers: List[str],
    media_base64: Optional[str] = None,
    media_type: Optional[str] = None,
    message_text: Optional[str] = None,
    button_url: Optional[str] = None,
    button_text: Optional[str] = None,
    caption: Optional[str] = None,
    content: Optional[str] = None
):
    results = []

    # ✅ Fix base64 padding
    def add_base64_padding(data: str) -> str:
        return data + "=" * (-len(data) % 4)

    # ✅ MIME type helper
    def get_mime_type_and_extension(media_type: str, media_bytes: bytes):
        if media_type == "pdf" or media_bytes.startswith(b"%PDF"):
            return "application/pdf", "file.pdf"
        elif media_type == "jpg":
            return "image/jpeg", "file.jpg"
        elif media_type == "png":
            return "image/png", "file.png"
        else:
            return "application/octet-stream", "file.bin"

    headers = {
        "Authorization": f"Bearer {credentials['api_key']}",
        "Content-Type": "application/json"
    }

    async with httpx.AsyncClient() as client:
        for phone_number in phone_numbers:
            clean_number = phone_number.lstrip("+")
            try:
                # ✅ Assume session is active for now
                session_active = True

                if session_active:
                    # 1️⃣ Send media only if base64 is not empty
                    if media_base64 and media_base64.strip() and media_type:
                        url = f"https://live-mt-server.wati.io/{credentials['tenant_id']}/api/v1/sendSessionFile/{clean_number}"
                        media_bytes = base64.b64decode(add_base64_padding(media_base64))
                        mime_type, file_name = get_mime_type_and_extension(media_type, media_bytes)
                        combined_caption = f"{caption or ''}\n{content or ''}".strip()
                        files = {
                            "file": (file_name, BytesIO(media_bytes), mime_type),
                            "caption": (None, combined_caption),
                        }
                        response = await client.post(url, headers=headers, files=files)
                        response.raise_for_status()
                        results.append({
                            "status": "Success",
                            "phone_number": clean_number,
                            "response": response.json()
                        })

                    # 2️⃣ Send text only if message_text is not empty
                    elif message_text and message_text.strip():
                        url = f"https://live-mt-server.wati.io/{credentials['tenant_id']}/api/v1/sendSessionMessage/{clean_number}"
                        payload = {"messageText": message_text.strip()}
                        response = await client.post(url, headers=headers, json=payload)
                        response.raise_for_status()
                        results.append({
                            "status": "Success",
                            "phone_number": clean_number,
                            "response": response.json()
                        })

                    # 3️⃣ Send button only if button_url is not empty
                    elif button_url and button_url.strip():
                        url = f"https://live-mt-server.wati.io/{credentials['tenant_id']}/api/v1/sendSessionMessage/{clean_number}"
                        payload = {"messageText": f"{button_text or 'Click here'}: {button_url.strip()}"}
                        response = await client.post(url, headers=headers, json=payload)
                        response.raise_for_status()
                        results.append({
                            "status": "Success",
                            "phone_number": clean_number,
                            "response": response.json()
                        })

                    else:
                        results.append({
                            "status": "Error",
                            "phone_number": clean_number,
                            "error": "No content to send. Provide media, message_text, or button_url."
                        })

            except httpx.HTTPStatusError as e:
                results.append({
                    "status": "Error",
                    "phone_number": clean_number,
                    "error": f"HTTP error: {e.response.text}",
                    "status_code": e.response.status_code,
                })
            except httpx.RequestError as e:
                results.append({
                    "status": "Error",
                    "phone_number": clean_number,
                    "error": f"Request error: {str(e)}",
                    "status_code": 500,
                })
            except Exception as e:
                results.append({
                    "status": "Error",
                    "phone_number": clean_number,
                    "error": f"Unexpected error: {str(e)}",
                    "status_code": 500,
                })

    return results

##########################################################################################################################

async def send_wati_text_message(
    credentials: dict,
    phone_numbers: List[str],
    message_text: str
):
    if not message_text or not message_text.strip():
        raise ValueError("message_text cannot be empty")

    headers = {
        "Authorization": f"Bearer {credentials['api_key']}",
        "Content-Type": "application/json"
    }

    results = []
    

    async with httpx.AsyncClient() as client:
        for phone_number in phone_numbers:
            clean_number = phone_number.lstrip("+")
            try:
                url = f"https://live-mt-server.wati.io/{credentials['tenant_id']}/api/v1/sendSessionMessage/{clean_number}"
                payload = {"type": "text", "text": message_text.strip()}  # ✅ correct structure
                print("Payload being sent:", payload)
                response = await client.post(url, headers=headers, json=payload)
                response.raise_for_status()
                results.append({
                    "status": "Success",
                    "phone_number": clean_number,
                    "response": response.json()
                })
            except httpx.HTTPStatusError as e:
                results.append({
                    "status": "Error",
                    "phone_number": clean_number,
                    "error": f"HTTP error: {e.response.text}",
                    "status_code": e.response.status_code
                })
            except httpx.RequestError as e:
                results.append({
                    "status": "Error",
                    "phone_number": clean_number,
                    "error": f"Request error: {str(e)}",
                    "status_code": 500
                })
            except Exception as e:
                results.append({
                    "status": "Error",
                    "phone_number": clean_number,
                    "error": f"Unexpected error: {str(e)}",
                    "status_code": 500
                })

    return results

#####################################################################################################################################################################


import httpx
import asyncio
import urllib.parse
from typing import List

async def send_wati_session_messages(session_key: str, tenant_id: str, phone_numbers: List[str], message_text: str):
    headers = {
        "Authorization": f"Bearer {session_key}",
        "Content-Type": "application/json"
    }

    results = []

    async with httpx.AsyncClient() as client:
        for phone in phone_numbers:
            clean_number = phone.lstrip("+")
            encoded_msg = urllib.parse.quote(message_text.strip())
            url = f"https://live-mt-server.wati.io/{tenant_id}/api/v1/sendSessionMessage/{clean_number}?messageText={encoded_msg}"
            try:
                resp = await client.post(url, headers=headers)
                resp.raise_for_status()
                try:
                    resp_json = resp.json()
                except ValueError:
                    resp_json = {"result": False, "info": "Empty or invalid JSON response"}
                results.append({"status": "Success", "phone": clean_number, "response": resp_json})
            except httpx.HTTPStatusError as e:
                results.append({"status": "Error", "phone": clean_number, "error": f"HTTP error: {e.response.text}", "status_code": e.response.status_code})
            except Exception as e:
                results.append({"status": "Error", "phone": clean_number, "error": str(e), "status_code": 500})

    return results



@providerconfigtriggerrouter.post("/triggerprovider1")
async def trigger_provider_email(
    body: Body,
    request:Request,
    db: Session = Depends(get_db),
    Authorize: AuthJWT = Depends()
):
    # ✅ Authorization
    current_user_id, current_org_id, language = authorize_endpoint(request,
        Authorize, include_usersettings=True
    )
    preferred_language = GLOBAL_LANGUAGES_MAP.get(language, "en")

    # ✅ Fetch header
    header = (
        db.query(STPOrgProviderConnectionSettingsHeader)
        .filter(
            STPOrgProviderConnectionSettingsHeader.RecId == body.HeaderId,
            STPOrgProviderConnectionSettingsHeader.OrganizationId == current_org_id,
            STPOrgProviderConnectionSettingsHeader.IsActive == True
        )
        .first()
    )
    if not header:
        raise HTTPException(status_code=404, detail="Header not found")

    # ✅ Get WATI credentials
    credentials = get_wati_credentials(
        organization_id=current_org_id,
        RecId=body.HeaderId,
        db=db
    )

    if "api_key" not in credentials:
        raise HTTPException(status_code=400, detail="WATI API key not found")

    # ✅ Send messages
    results = []
    for phone in body.phone_numbers:
        result = await send_wati_session_messages(
            session_key=credentials['api_key'],  # must be active session key
            tenant_id=credentials['tenant_id'],
            phone_numbers=[phone],
            message_text=body.message_text
        )
        results.extend(result)

    # ✅ Return response
    success_message = f"Message sent successfully to {body.phone_numbers}"
    translated_message = translate_message(success_message, preferred_language)

    return JSONResponse(
        status_code=201,
        content={
            "detail": {
                "message": translated_message,
                "using_header": body.HeaderId,
                "credentials_used": credentials,
                "wati_results": results
            }
        }
    )

####################################################################################################################################





def send_email_sendgrid(
    to_emails: List[str],
    subject: str,
    html_content: str,
    from_email: str,
    sendgrid_api_key: str
) -> str:
    """
    Send an email via SendGrid.

    Args:
        to_emails (List[str]): List of recipient emails.
        subject (str): Email subject.
        html_content (str): Email content in HTML.
        from_email (str): Verified sender email.
        sendgrid_api_key (str): SendGrid API key.

    Returns:
        str: Message ID of the sent email.
    """
    message = Mail(
        from_email=from_email,
        to_emails=to_emails,
        subject=subject,
        html_content=html_content
    )
    
    try:
        sg = SendGridAPIClient(sendgrid_api_key)
        response = sg.send(message)
        return f"Email sent successfully! Status code: {response.status_code}"
    except Exception as e:
        return f"Error sending email: {e}"
    

def send_outlook_email(sender: str, password: str, recipient: str, subject: str, body: str) -> None:
    """
    Send an email using Outlook SMTP with credentials from DB/config.
    
    Args:
        sender (str): Outlook email address (from DB/config)
        password (str): Password or App Password (from DB/config)
        recipient (str): Recipient email address
        subject (str): Email subject
        body (str): Email body (plain text)
    """
    if not sender or not password:
        raise ValueError("Sender email and password must be provided")

    email = EmailMessage()
    email["From"] = sender
    email["To"] = recipient
    email["Subject"] = subject
    email.set_content(body)

    with smtplib.SMTP("smtp-mail.outlook.com", 587) as smtp:
        smtp.starttls()
        smtp.login(sender, password)
        smtp.send_message(email)

    print(f"✅ Email sent to {recipient}")
    

@providerconfigtriggerrouter.post("/triggerprovider")
def trigger_provider_email(
    body: Body, 
    request:Request,             
    db: Session = Depends(get_db),
    Authorize: AuthJWT = Depends()
):
    # ✅ Authorization
    current_user_id, current_org_id, language = authorize_endpoint(request,
        Authorize, include_usersettings=True
    )
    preferred_language = GLOBAL_LANGUAGES_MAP.get(language, "en")

    # ✅ Fetch header
    header = (
        db.query(STPOrgProviderConnectionSettingsHeader)
        .filter(
            STPOrgProviderConnectionSettingsHeader.RecId == body.HeaderId,
            STPOrgProviderConnectionSettingsHeader.OrganizationId == current_org_id,
            STPOrgProviderConnectionSettingsHeader.IsActive == True
        )
        .first()
    )
    if not header:
        raise HTTPException(status_code=404, detail="Header not found")

    # ✅ Fetch lines (sender config)
    lines = (
        db.query(STPOrgProviderConnectionSettingsLines)
        .filter(
            STPOrgProviderConnectionSettingsLines.OrgProviderConnectionSettingsHeaderRefRecId == body.HeaderId,
            STPOrgProviderConnectionSettingsLines.OrganizationId == current_org_id,
            STPOrgProviderConnectionSettingsLines.IsActive == True
        )
        .all()
    )
    config_map = {line.Key: line.Value for line in lines}

    # ✅ Sender credentials from DB
    sender_name = body.UserName
    sender_email = body.Email
    if not sender_email:
        raise HTTPException(status_code=400, detail="Sender email not configured in provider settings")

    # ✅ Recipient info from request body
    recipient_name = body.UserName
    recipient_email = body.Email
    if not recipient_email:
        raise HTTPException(status_code=400, detail="Recipient email not provided")

    # ✅ Build email content
    subject = "Provider Email Setup"
    body_text = f"""
    Hi {recipient_name},

    Test Email from Digi Notifications

    Regards,
    DigiDelight Team
    """

    # ✅ Determine send method automatically
    if "BREVO_API_KEY" in config_map:
        send_method = "API"
    elif "USERNAME" in config_map:
        send_method = "SMTP"
    elif "SENDGRID_API_KEY" in config_map:
        send_method ="SendGrid"
    elif "SMTP_MICROSOFT" in config_map:
        send_method ="Microsoft"
    else:
        raise HTTPException(status_code=400, detail="No email sending credentials configured")

    # ✅ Send email
    if send_method == "API":
        api_key = config_map.get("BREVO_API_KEY")
        send_email(
            to=recipient_email,
            subject=subject,
            body=body_text,
            sender=sender_email,
            sender_name=sender_name,
            api_key=api_key
        )
    elif send_method == "SMTP":
        smtp_user = config_map.get("USERNAME")
        smtp_pass = config_map.get("PASSWORD")
        smtp_host = config_map.get("SMTP_HOST", "smtp.gmail.com")
        smtp_port = int(config_map.get("SMTP_PORT", 587))  # default TLS port

        send_email_smtp(
            to=recipient_email,
            subject=subject,
            body=body_text,
            sender=sender_email,
            sender_name=sender_name,
            smtp_user=smtp_user,
            smtp_pass=smtp_pass,
            smtp_host=smtp_host,
            smtp_port=smtp_port
        )
    elif send_method == "SendGrid":
        send_grid = config_map.get("SENDGRID_API_KEY")
        send_from_mail = config_map.get("FROM_EMAIL")

        result = send_email_sendgrid(
            to_emails=[recipient_email], 
            subject=subject,
            html_content=body_text,  
            from_email=send_from_mail,
            sendgrid_api_key=send_grid
        )
        print(result)  # optional logging
        
    elif send_method == "Microsoft":
        send_password = config_map.get("PASSWORD_MICROSOFT")
        send_from_mail = config_map.get("SMTP_MICROSOFT")

        send_outlook_email(
            sender=send_from_mail,
            password=send_password,
            recipient=recipient_email,
            subject=subject,
            body=body_text
        )



    # ✅ Return response
    success_message = f"Email sent successfully to {recipient_email} using {send_method}"
    translated_message = translate_message(success_message, preferred_language)

    return JSONResponse(
        status_code=201,
        content={
            "detail": {
                "message": translated_message,
                "using_header": body.HeaderId,
                "config_used": config_map
            }
        }
    )




async def send_wati_session_messages(session_key: str, tenant_id: str, phone_numbers: List[str], message_text: str):
    headers = {
        "Authorization": f"Bearer {session_key}",
        "Content-Type": "application/json"
    }

    results = []

    async with httpx.AsyncClient() as client:
        for phone in phone_numbers:
            clean_number = phone.lstrip("+")
            encoded_msg = urllib.parse.quote(message_text.strip())
            url = f"https://live-mt-server.wati.io/{tenant_id}/api/v1/sendSessionMessage/{clean_number}?messageText={encoded_msg}"
            try:
                resp = await client.post(url, headers=headers)
                resp.raise_for_status()
                try:
                    resp_json = resp.json()
                except ValueError:
                    resp_json = {"result": False, "info": "Empty or invalid JSON response"}
                results.append({"status": "Success", "phone": clean_number, "response": resp_json})
            except httpx.HTTPStatusError as e:
                results.append({"status": "Error", "phone": clean_number, "error": f"HTTP error: {e.response.text}", "status_code": e.response.status_code})
            except Exception as e:
                results.append({"status": "Error", "phone": clean_number, "error": str(e), "status_code": 500})

    return results

# # Example usage
# session_key = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJqdGkiOiIwNTNjZGJlNC05NzFkLTRkMDAtOGRlMS0xOWNiNjA0NmUzOGMiLCJ1bmlxdWVfbmFtZSI6ImJhbGFqaWVlcGFAc3RheWNvbm5lY3QuaW8iLCJuYW1laWQiOiJiYWxhamllZXBhQHN0YXljb25uZWN0LmlvIiwiZW1haWwiOiJiYWxhamllZXBhQHN0YXljb25uZWN0LmlvIiwiYXV0aF90aW1lIjoiMDkvMjMvMjAyNSAxMTo1OTo0NiIsInRlbmFudF9pZCI6IjIwMDA4OSIsImRiX25hbWUiOiJtdC1wcm9kLVRlbmFudHMiLCJodHRwOi8vc2NoZW1hcy5taWNyb3NvZnQuY29tL3dzLzIwMDgvMDYvaWRlbnRpdHkvY2xhaW1zL3JvbGUiOiJBRE1JTklTVFJBVE9SIiwiZXhwIjoyNTM0MDIzMDA4MDAsImlzcyI6IkNsYXJlX0FJIiwiYXVkIjoiQ2xhcmVfQUkifQ.pDV6zAOQHy0x2EhYpJmX8W-aHxDUkjIMnrijOr2LoW4"  # Replace with actual active session key
# tenant_id = "200089"
# phone_numbers = ["+919553621408"]
# message_text = "Hello from DigiDelight 🎉"

# results = asyncio.run(send_wati_session_messages(session_key, tenant_id, phone_numbers, message_text))
# print(results)



#######################


# API Key ID: YJI8ooi0Sa6ulAvh2YPCwg	
# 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




# from email.message import EmailMessage
# import smtplib



# sender = "digixpense@outlook.com"
# password = "hizzzoucainhnjet"  # your app password
# recipient = "recipient@example.com"

# msg = EmailMessage()
# msg["From"] = sender
# msg["To"] = recipient
# msg["Subject"] = "Test Email"
# msg.set_content("Hello from DigiDelight!")

# with smtplib.SMTP("smtp-mail.outlook.com", 587) as smtp:
#     smtp.starttls()
#     smtp.login(sender, password)
#     smtp.send_message(msg)
