from datetime import timezone
from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.responses import JSONResponse
from fastapi_jwt_auth_md import AuthJWT
from requests import Session
from api.v1.Authentication.authhelper import authorize_endpoint
from common.crud_helpers import FilterParams, create_record, deactivate_record, fetch_records, update_record
from common.exception.errors import CreationRecord, NotFoundError
from common.locking import lock_and_add_key, release_lock
from error_handling import handle_exception, translate_message
from middleware.Rolebased_Middleware import GLOBAL_LANGUAGES_MAP, get_db
from models.transaction_models import STPChannels,SYSMessageQueue
from multipleobjectfilter.filtrationdata import get_filtered_data
from schemas.channels import ChannelsUpdate,ChannelsCreate
from schemas.message import MessageQueueCreate


channelsrouter = APIRouter()



@channelsrouter.get("/channels")
def channels(request: Request,
              filter_query: Annotated[FilterParams, Query()],
              Authorize: AuthJWT = Depends(),
              db:Session=Depends(get_db)
              ):  # type: ignore
    """
    TableName:`STPChannels`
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
            model=STPChannels,
            **filter_query.model_dump(exclude={"lock_id", "screen_name"})
        )
        
        # Return the fetcheduser data
        return users
   
    except Exception as ex:
        print("129", str(ex))
        errors,statuscode = handle_exception(ex,preferred_language)
        raise HTTPException(status_code=statuscode, detail={"message": errors})
    


@channelsrouter.post("/channels")
def channels(channel:ChannelsCreate, 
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
        create_record(db=db, model_class = STPChannels, current_user_id = current_user_id,data = channel.model_dump(exclude_unset=True))         
        
        # Commit the transaction
        db.commit()

        # Safe formatting of OrgId in the success message
        success_message = ("Channel's created Successfully")
        translated_message = translate_message(success_message, preferred_language)
        return JSONResponse(status_code=CreationRecord.code,content={"detail": {"message": translated_message}})

    except Exception as ex:
        errors,statuscode = handle_exception(ex,preferred_language)
        raise HTTPException(status_code=statuscode, detail={"message": errors})


@channelsrouter.put("/channels")
def channels(request:Request,
                  channels: ChannelsUpdate, 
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

        existing_channels = fetch_records(db,STPChannels, RecId=RecId)

        if existing_channels is None:
            error_message = ("Channels with RecId {RecId} Not found").format(RecId=RecId)
            raise HTTPException(status_code=NotFoundError.code, detail=error_message)

        # Extract sessionid from headers
        sessionid = request.headers.get('DigiSessionID')
        print("sessionid", sessionid)

        lock_and_add_key(table_name=screen_name, organization_id = current_organization_id,user_id = current_user_id, sessionid = sessionid, lock_id = RecId)
        org = update_record(model_instance=existing_channels[0],
                         data = channels.model_dump(exclude_unset=True),
                    )
        db.commit()
        release_lock(table_name = screen_name, organization_id=current_organization_id, lock_id = RecId, sessionid = sessionid)

        success_message = (f"Channels is updated Successfully")
        translated_message = translate_message(success_message, preferred_language)
        return JSONResponse(status_code=280,content={"detail": {"message": translated_message}})
   
    
    except Exception as ex:
        errors,statuscode = handle_exception(ex,preferred_language)
        raise HTTPException(status_code=statuscode, detail={"message": errors})


@channelsrouter.delete("/channels")
def channels(request:Request,
            RecId: int = Query(..., description="Provide RecId to delete the Org Logo"), 
             db: Session = Depends(get_db), 
             Authorize: AuthJWT = Depends()): # type: ignore
    try:
        # Authorize and Extract UserId, OrganizationId and  from JWT token
        current_user_id, current_organization_id, language = authorize_endpoint(request,
            Authorize, include_usersettings=True
        )
        preferred_language = GLOBAL_LANGUAGES_MAP.get(language, "en")

        # Update the IsActive field to False
        deactivate_record(model=STPChannels, recid=RecId,user_id=current_user_id,db=db)
        db.commit()
        
        success_message = (f"Channels has been marked inactive.")
        translated_message = translate_message(success_message, preferred_language)
        return JSONResponse(status_code=204,content={"detail": {"message": translated_message}})

    except Exception as ex:
        errors,statuscode = handle_exception(ex,preferred_language)
        raise HTTPException(status_code=statuscode, detail={"message": errors})






webhook_router  = APIRouter()
@webhook_router.post("/messagequeue/")
async def create_message_queue_entry(
    request: MessageQueueCreate,
    db: Session = Depends(get_db),
    Authorize: AuthJWT = Depends()
):
    preferred_language = "en"   # fallback

    try:
        # -----------------------------------
        # 🔹 PRINT REQUEST HEADER (your ask)
        # -----------------------------------
        print("=== Incoming Message Queue Header ===")
        for k, v in request.__dict__.items():
            print(f"{k}: {v}")
        print("====================================")

        # -----------------------------------
        # 🔹 Auth
        # -----------------------------------
        current_user_id, current_organization_id, language = authorize_endpoint(request,
            Authorize, include_usersettings=True
        )
        preferred_language = GLOBAL_LANGUAGES_MAP.get(language, "en")

        # -----------------------------------
        # 🔹 Scheduled DateTime handling
        # -----------------------------------
        scheduled_dt = (
            request.ScheduledDateTime.astimezone(timezone.utc).replace(tzinfo=None)
            if request.ScheduledDateTime.tzinfo else request.ScheduledDateTime
        )

        # -----------------------------------
        # 🔹 Insert DB record
        # -----------------------------------
        new_entry = SYSMessageQueue(
            ScheduledDateTime=scheduled_dt,
            Status=request.Status,
            TransactionType=request.TransactionType,
            OrganizationId=request.OrganizationId,
            Payload=request.Payload,
            Channel=request.Channel,
            DISMessageId=request.DISMessageId,
            Provider=request.Provider,
            TransactionId=request.TransactionId,
            ContactId=request.ContactId,
            IsActive=request.IsActive,
        )

        db.add(new_entry)
        db.commit()

        return {
            "message": "Message queued successfully",
            "data": {
                "MessageId": new_entry.MessageId,
                "RecId": new_entry.RecId,
                "Status": new_entry.Status,
                "TransactionType": new_entry.TransactionType,
                "OrganizationId": new_entry.OrganizationId
            }
        }

    except Exception as ex:
        # -----------------------------------
        # 🔹 Safe error handling (fixes .detail issues)
        # -----------------------------------
        if hasattr(ex, "detail"):
            errors, statuscode = handle_exception(ex, preferred_language)
            raise HTTPException(status_code=statuscode, detail={"message": errors})

        # Fallback for JSONDecodeError or any non-FastAPI exception
        raise HTTPException(status_code=500, detail={"message": str(ex)})
