from datetime import datetime, timezone
import io
import os
import traceback
from typing import Annotated, Optional
from api.v1.Authentication.authhelper import authorize_endpoint, get_all_items1, register_new_user
from api.v1.Masters.Users.userandrolehelper import insert_profile, update_profile
from api.v1.Masters.Users.userseettingsfunctions import get_organization_settings
from common.phone_number_validation import validate_phones
from common.enums import UserStatus
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.responses import JSONResponse, StreamingResponse
from sqlalchemy import and_
from database.db_psql import catlog_db
from error_handling import handle_exception, translate_message
from middleware.Rolebased_Middleware import GLOBAL_LANGUAGES_MAP, get_db
from models.transaction_models import STPCountries, STPUserProfilePics, STPUserSettings, STPUsersList
from common.crud_helpers import FilterParams, create_record, deactivate_record, update_record,fetch_records
from common.locking import lock_and_add_key, release_lock
from multipleobjectfilter.filtrationdata import get_filtered_data
from common.convert_to_unix_timestamp import org_default_timezone_value
from sqlalchemy.orm import Session
from common.exception.errors import CreationRecord, NotFoundError, exception_errors
from fastapi_jwt_auth_md import AuthJWT
from schemas.users import CreateUsersList, Patchprofilepic, UpdateUserSettings, UpdateUsersList
from schemas.signup import SignUpUsers


userouter =APIRouter()


@userouter.get("/users")
def Users(request: Request,
              filter_query: Annotated[FilterParams, Query()],
              Authorize: AuthJWT = Depends(),
              db:Session=Depends(get_db)
              ):  # type: ignore
    """
    TableName:`STPUsersList`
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
        # Authorize the user and extract UserId, OrganizationId, and SubOrganizationId from the JWT token.
        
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
            filter_query.sort_by = "RecId,OrganizationId"
            filter_query.sort_by = filter_query.sort_by.split(",") if filter_query.sort_by else None
           
        # Fetch filtered organization data based on the current organizationId.
        users = get_filtered_data(
            db=db,
            model=STPUsersList,
            org_id=current_organization_id,
            **filter_query.model_dump(exclude={"lock_id", "screen_name"})
        )
        
        # Return the fetcheduser data
        return users
   
    except Exception as ex:
        errors,statuscode = handle_exception(ex,preferred_language)
        raise HTTPException(status_code=statuscode, detail={"message": errors})
    
@userouter.post("/users")
def users(
    users: CreateUsersList, 
    request: Request,
    db: Session = Depends(catlog_db),
    Authorize: AuthJWT = Depends()  # type: ignore
):
    try:
        # Authorize and Extract UserId, OrganizationId and SubOrganization from JWT token
        current_user_id, current_organization_id, language = authorize_endpoint(request,
            Authorize, include_usersettings=True
        )
        preferred_language = GLOBAL_LANGUAGES_MAP.get(language, "en")
        user_ip = request.client.host

        # Prepare catalog user schema
        user_data = {
            "UserId": users.Email,
            "TenantId": current_organization_id,
            "UserName": users.UserName,
            "Email": users.Email,
            "UserStatus": "Created",
            "TourStatus": "Active",
            "IsSuperAdmin": False,
            "SaasRole": "User",
            "ProductId": os.getenv("ProductId"),
        }
        user_schema = SignUpUsers(**user_data)

        # Register new user in catalog DB
        user_result = register_new_user(
            db, user_schema, datetime.utcnow(), user_ip, notification=True
        )
        db.commit()

        # Get transactional DB session details
        transactional_db_details = get_all_items1(current_organization_id, db)
        if not transactional_db_details:
            raise HTTPException(status_code=404, detail="Invalid database connection details")

        # Insert into transactional DB
        with transactional_db_details() as transactional_session:
            user_trans = {
                "UserId": users.Email,
                "OrganizationId": current_organization_id,
                "UserName": users.UserName,
                "PasswordHash" : user_result["PasswordHash"],
                "Email": users.Email,
                "UserStatus": "Created",
                "TourStatus": "Active",
                "IsSuperAdmin": False,
                "CreatedBy" : current_user_id,
                "ModifiedBy" : current_user_id,
                "UserRole": "User",
            }
            user_table = STPUsersList(**user_trans)  # ORM Model, not Pydantic
            transactional_session.add(user_table)
            transactional_session.flush()

            org_settings_data = get_organization_settings(transactional_session, current_organization_id)  
            defaulttimezonevalue = transactional_session.query(STPCountries).filter(STPCountries.DefaultTimezoneId ==org_settings_data.DefaultTimeZone).first()
            user_settings_data = {
            "UserId": users.Email,
            "DefaultTimeZone": org_settings_data.DefaultTimeZone,
            "DefaultLanguageId": org_settings_data.DefaultLanguageId,
            "DefaultDateFormat": org_settings_data.DefaultDateFormat,
            "DefaultTimeZoneValue":defaulttimezonevalue.TimezoneValue,
            "ThemeDirection": org_settings_data.ThemeDirection,
            "CreatedBy" : current_user_id,
            "ModifiedBy" : current_user_id,
            "OrganizationId":current_organization_id,
            # Add other fields from createsettings if needed
            }

            new_user_setting  = STPUserSettings(**user_settings_data)
            transactional_session.add(new_user_setting )
            transactional_session.commit()


        # Success response
        success_message = "Users created Successfully"
        translated_message = translate_message(success_message, preferred_language)
        return JSONResponse(
            status_code=CreationRecord.code,
            content={"detail": {"message": translated_message}},
        )

    except Exception as ex:
        print("129", str(ex))
        errors, statuscode = handle_exception(ex, preferred_language)
        raise HTTPException(status_code=statuscode, detail={"message": errors})


@userouter.put("/users")
def users(request:Request,
                  usersettings: UpdateUsersList, 
                  screen_name: str = Query(default='',description="Provide  Screen name  for locing record"),
                  RecId: int = Query(..., description="Provide RecId to update the organization"),
                  db: Session = Depends(get_db),
                  Authorize: AuthJWT = Depends()): # type: ignore
    try:
        # Authorize and Extract UserId, OrganizationId and SubOrganization from JWT token
        current_user_id, current_organization_id, language = authorize_endpoint(request,
            Authorize, include_usersettings=True
        )
        preferred_language = GLOBAL_LANGUAGES_MAP.get(language, "en")

        existing_user = fetch_records(db,STPUsersList, RecId=RecId)

        if existing_user is None:
            error_message = ("Users with RecId {RecId} Not found").format(RecId=RecId)
            raise HTTPException(status_code=NotFoundError.code, detail=error_message)

        # Extract sessionid from headers
        sessionid = request.headers.get('DigiSessionID')
        print("sessionid", sessionid)

        lock_and_add_key(table_name=screen_name, organization_id = current_organization_id,user_id = current_user_id, sessionid = sessionid, lock_id = RecId)
        org = update_record(model_instance=existing_user[0],
                         data = usersettings.model_dump(exclude_unset=True),
                    )
        db.commit()
        release_lock(table_name = screen_name, organization_id=current_organization_id, lock_id = RecId, sessionid = sessionid)

        success_message = (f"User's is updated Successfully")
        translated_message = translate_message(success_message, preferred_language)
        return JSONResponse(status_code=280,content={"detail": {"message": translated_message}})
   
    
    except Exception as ex:
        errors,statuscode = handle_exception(ex,preferred_language)
        raise HTTPException(status_code=statuscode, detail={"message": errors})



userprofilepicsrouter = APIRouter()

@userprofilepicsrouter.get("/userprofilepictures")
def UserProfilePictures(request: Request,UserId: str = Query(..., description="Provide UserId to fetch the profile picture"),
                      db: Session = Depends(get_db),
                      Authorize: AuthJWT = Depends()): # type: ignore

    try:
        # Authorize and Extract UserId, OrganizationId and SubOrganization from JWT token
        
        current_user_id, current_organization_id, language = authorize_endpoint(request,
            Authorize, include_usersettings=True
        )
        preferred_language = GLOBAL_LANGUAGES_MAP.get(language, "en")

        # Retrieve ProfilePictures  record from the database
        
        logo_record = db.query(STPUserProfilePics).filter(STPUserProfilePics.UserId == UserId,
                                                          STPUserProfilePics.OrganizationId==current_organization_id).first()
        if not logo_record:
           return ("No Record")
        # Serve the file directly as a stream

        file_data = logo_record.ProfilePicture

        return StreamingResponse(io.BytesIO(file_data), media_type="application/octet-stream", headers={"Content-Disposition": f"attachment; filename={logo_record.UserId}"})

    except Exception as ex:
        print("koomnofnewipfn",str(ex))          
        errors,statuscode = handle_exception(ex,preferred_language)
        raise HTTPException(status_code=statuscode, detail={"message": errors})


@userprofilepicsrouter.patch("/userprofiles")
def UserProfiles(request: Request,profilepic: Patchprofilepic, UserId: str = Query(..., description="Provide UserId to update the record"), 
                  db: Session = Depends(get_db), 
                 Authorize: AuthJWT = Depends()): # type: ignore
    try:

        # Authorize and Extract UserId, OrganizationId and SubOrganization from JWT token
        current_user_id, current_organization_id, language = authorize_endpoint(request,
            Authorize, include_usersettings=True
        )
        preferred_language = GLOBAL_LANGUAGES_MAP.get(language, "en")

        # Check if the user profile exists
        user_profile = db.query(STPUserProfilePics).filter(STPUserProfilePics.UserId == UserId).first()
        if user_profile:
            # Update the existing user profile with new data
            update_profile(db, UserId, profilepic, current_user_id, current_organization_id)
            success_message = (f"UserProfile with id {UserId} successfully updated")
        else:
            # Insert a new user profile
            insert_profile(db, UserId, profilepic, current_user_id, current_organization_id)
            success_message =(f"UserProfile with id {UserId} successfully inserted")

        # Commit the transaction
        db.commit()

        # # Indicate successful update or insertion with an HTTPException
        translated_message = translate_message(success_message, preferred_language)
        return JSONResponse(status_code=280,content={"detail": {"message": translated_message}})

    except Exception as ex:
        errors,statuscode = handle_exception(ex,preferred_language)
        raise HTTPException(status_code=statuscode, detail={"message": errors})





usersettingsrouter = APIRouter()



@usersettingsrouter.get("/usersetttings")
def usersetttings(request: Request,
              filter_query: Annotated[FilterParams, Query()],
              Authorize: AuthJWT = Depends(),
              db:Session=Depends(get_db)
              ):  # type: ignore
    """
    TableName:`STPUserSettings`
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
        # Authorize the user and extract UserId, OrganizationId, and SubOrganizationId from the JWT token.
        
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
            filter_query.sort_by = "RecId,OrganizationId"
            filter_query.sort_by = filter_query.sort_by.split(",") if filter_query.sort_by else None
           
        # Fetch filtered organization data based on the current organizationId.
        users = get_filtered_data(
            db=db,
            model=STPUserSettings,
            org_id=current_organization_id,
            **filter_query.model_dump(exclude={"lock_id", "screen_name"})
        )
        
        # Return the fetcheduser data
        return users
   
    except Exception as ex:
        errors,statuscode = handle_exception(ex,preferred_language)
        raise HTTPException(status_code=statuscode, detail={"message": errors})
    





@usersettingsrouter.put("/usersetttings")
def usersetttings(request:Request,
                  usersettings: UpdateUserSettings, 
                  screen_name: str = Query(default='',description="Provide  Screen name  for locing record"),
                  RecId: int = Query(..., description="Provide RecId to update the organization"),
                  db: Session = Depends(get_db),
                  Authorize: AuthJWT = Depends()): # type: ignore
    try:
        # Authorize and Extract UserId, OrganizationId and SubOrganization from JWT token
        current_user_id, current_organization_id, language = authorize_endpoint(request,
            Authorize, include_usersettings=True
        )
        preferred_language = GLOBAL_LANGUAGES_MAP.get(language, "en")

        existing_organization = fetch_records(db,STPUserSettings, RecId=RecId)

        if existing_organization is None:
            error_message = ("User Settings with RecId {RecId} Not found").format(RecId=RecId)
            raise HTTPException(status_code=NotFoundError.code, detail=error_message)

        # Extract sessionid from headers
        sessionid = request.headers.get('DigiSessionID')
        print("sessionid", sessionid)

        lock_and_add_key(table_name=screen_name, organization_id = current_organization_id,user_id = current_user_id, sessionid = sessionid, lock_id = RecId)
        org = update_record(model_instance=existing_organization[0],
                         data = usersettings.model_dump(exclude_unset=True),
                    )
        db.commit()
        release_lock(table_name = screen_name, organization_id=current_organization_id, lock_id = RecId, sessionid = sessionid)

        success_message = (f"User Settings is updated Successfully")
        translated_message = translate_message(success_message, preferred_language)
        return JSONResponse(status_code=280,content={"detail": {"message": translated_message}})
   
    
    except Exception as ex:
        errors,statuscode = handle_exception(ex,preferred_language)
        raise HTTPException(status_code=statuscode, detail={"message": errors})


