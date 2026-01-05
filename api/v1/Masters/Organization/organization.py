from typing import Annotated, List

from fastapi.responses import JSONResponse
from api.v1.Authentication.authhelper import authorize_endpoint
from common.emailvalidation import validate_emails
from common.exception.errors import CreationRecord, NotFoundError
from common.phone_number_validation import validate_phones
from error_handling import handle_exception, translate_message
from common.crud_helpers import FilterParams, create_record, deactivate_record, fetch_records, update_record
from multipleobjectfilter.filtrationdata import get_filtered_data
from common.locking import lock_and_add_key, release_lock
from middleware.Rolebased_Middleware import GLOBAL_LANGUAGES_MAP, get_db
from fastapi import APIRouter,Depends, HTTPException, Query, Request
from models.transaction_models import STPChannels, STPOrgProviderConnectionSettingsHeader,STPORGProviderConnectionDetails,STPOrgProviderConnectionSettingsLines, STPOrgTemplates, STPOrganization, STPOrganizationProfile, STPOrganizationSettings, STPProvider, STPProviderConnectionSettings
from fastapi_jwt_auth_md import AuthJWT
from fastapi import Query    
from sqlalchemy.orm import Session

from schemas.organizations import OrgProviderConnectionSettingsCreate, OrgProviderConnectionSettingsLineUpdate, OrgProviderConnectionSettingsUpdate, OrgProviderConnectionSettingsconnect, OrgTemplatesCreate, OrgTemplatesUpdate, PatchOrganisationProfilePicture, UpdateOrganization, UpdateOrgsetting

organizationrouter = APIRouter()



@organizationrouter.get("/organizations")
def organizations(request: Request,
              filter_query: Annotated[FilterParams, Query()],
              Authorize: AuthJWT = Depends(),
              db:Session=Depends(get_db)
              ):  # type: ignore
    """
    API endpoint to fetch organization data based on user access and filter parameters.

    Table name: `STPOrganization`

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
        current_user_id, current_organization_id, language = authorize_endpoint(
            request,Authorize, include_usersettings=True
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
        organizations = get_filtered_data(
            db=db,
            model=STPOrganization,
            org_id=current_organization_id,
            **filter_query.model_dump(exclude={"lock_id", "screen_name"})
        )
        
        # Return the fetched organization data.
        return organizations
   
    except Exception as ex:
        errors,statuscode = handle_exception(ex,preferred_language)
        raise HTTPException(status_code=statuscode, detail={"message": errors})
    



@organizationrouter.put("/organizations")
def Organizations(request:Request,
                  organization: UpdateOrganization, 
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

        existing_organization = fetch_records(db,STPOrganization, RecId=RecId)

        if existing_organization is None:
            error_message = ("Organization with RecId {RecId} Not found").format(RecId=RecId)
            raise HTTPException(status_code=NotFoundError.code, detail=error_message)

        # Extract sessionid from headers
        sessionid = request.headers.get('DigiSessionID')
        print("sessionid", sessionid)

        lock_and_add_key(table_name=screen_name, organization_id = current_organization_id,user_id = current_user_id, sessionid = sessionid, lock_id = RecId)

        # Validate phone number fields using a generic function and handle invalid formats.
        field_phone_pairs = [('PrimaryContactNumber', organization.PrimaryContactNumber),('BillingContactNumber', organization.BillingContactNumber)]
        phone_number_error=validate_phones(field_phone_pairs)
        
        # if organization.EmailId :
        #     validate_emails([('EmailId', organization.EmailId)])


        email_fields = [('BillingContactEmailId', organization.BillingContactEmailId)]
        email_error = validate_emails(email_fields)

        org = update_record(model_instance=existing_organization[0],
                         data = organization.model_dump(exclude_unset=True),
                    )
        OrgName = org.OrganizationName
        OrgId = org.OrganizationId
        db.commit()
        release_lock(table_name = screen_name, organization_id=current_organization_id, lock_id = RecId, sessionid = sessionid)

        success_message = f"Organization {OrgName}-{OrgId} is updated Successfully"
        translated_message = translate_message(success_message, preferred_language)
        return JSONResponse(status_code=280,content={"detail": {"message": translated_message}})
   
    
    except Exception as ex:
        errors,statuscode = handle_exception(ex,preferred_language)
        raise HTTPException(status_code=statuscode, detail={"message": errors})






Orgsettingsrouter = APIRouter()


@Orgsettingsrouter.get("/orgsettings")
def orgsettings(request: Request,
                filter_query: Annotated[FilterParams, Query()],
                Authorize: AuthJWT = Depends(),
                db: Session = Depends(get_db)
                ): # type: ignore
    """
    API endpoint to fetch orgsettings data based on user access and filter parameters.

    Table name: `STPOrganizationSettings`

    Args:
        request (Request): The HTTP request object containing headers and other metadata.
        filter_query (FilterParams): Query parameters used for filtering the data.
        Authorize (AuthJWT): Dependency for handling JWT-based authorization.
        db (Session): Database session dependency used to interact with the database.

    Returns:
        JSON response: Filtered orgsettings data or an error message in case of failure.
        """
    try:
       
        current_user_id, current_organization_id, language = authorize_endpoint(request,
            Authorize, include_usersettings=True
        )
        preferred_language = GLOBAL_LANGUAGES_MAP.get(language, "en")

        # Extract sessionid from headers
        sessionid = request.headers.get('DigiSessionID')
        print("sessionid", sessionid)

        # Use the utility function to extract RecId
        lock_and_add_key(table_name=filter_query.screen_name, organization_id = current_organization_id,user_id = current_user_id, sessionid = sessionid, lock_id = filter_query.lock_id)
       
        if filter_query.sort_by is None:
            filter_query.sort_by = "RecId,OrganizationId"
            filter_query.sort_by = filter_query.sort_by.split(",") if filter_query.sort_by else None

        # Fetch data based on current_organization_id and current_sub_organization_id
        Orgsettings = get_filtered_data(db=db,
                                      model=STPOrganizationSettings,
                                      org_id=current_organization_id,
                                      user_id=current_user_id,
                                    **filter_query.model_dump(exclude={"lock_id","screen_name"}))
        return Orgsettings
    
    except Exception as ex:
        errors,statuscode = handle_exception(ex,preferred_language)
        raise HTTPException(status_code=statuscode, detail={"message": errors})
    



# Your existing update endpoint code with DefaultCurrency handling


@Orgsettingsrouter.put("/orgsettings")
def Orgsettings(request:Request,
                orgsettings: UpdateOrgsetting,
                RecId: int = Query(..., description="Provide RecId to update the org settings"), 
                screen_name: str = Query(default='',description="Provide  Screen name  for locing record"),
                db: Session = Depends(get_db),
                Authorize: AuthJWT = Depends()): # type: ignore
    try:
        # Authorize and Extract UserId, OrganizationId and SubOrganization from JWT token
        current_user_id, current_organization_id, language = authorize_endpoint(request,
            Authorize, include_usersettings=True
        )
        preferred_language = GLOBAL_LANGUAGES_MAP.get(language, "en")

        # Retrieve the existing orgsettings instance from the database
        orgsettings_instance = fetch_records(db,STPOrganizationSettings, RecId=RecId,OrganizationId =current_organization_id)
        if orgsettings_instance is None:
            error_message = ("Organizationsettings with RecId {RecId} Not found").format(RecId=RecId)
            raise HTTPException(status_code=404, detail=error_message)
       
       # Extract sessionid from headers
        sessionid = request.headers.get('DigiSessionID')




        # Update Orgsettings fields
        settings = update_record(model_instance=orgsettings_instance[0],
                        data = orgsettings.model_dump(exclude_unset=True),
                        user_id = current_user_id
                    )  


        # Commit the transaction
        db.commit()
        
        release_lock(table_name = screen_name, organization_id=current_organization_id,  lock_id = RecId, sessionid = sessionid)
        
        success_message = (f"organizationSettings is updated Successfully")
        translated_message = translate_message(success_message, preferred_language)
        return JSONResponse(status_code=280,content={"detail": {"message": translated_message}})
    
    except Exception as ex:
        errors,statuscode = handle_exception(ex,preferred_language)
        raise HTTPException(status_code=statuscode, detail={"message": errors})




Orgprofilepicturerouter = APIRouter()


@Orgprofilepicturerouter.get("/profilepicture")
def orgprofilepicturer(request: Request,
                filter_query: Annotated[FilterParams, Query()],
                Authorize: AuthJWT = Depends(),
                db: Session = Depends(get_db)
                ): # type: ignore
    """
        API endpoint to fetch orgsettings data based on user access and filter parameters.

        Table name: `STPOrganizationProfile`

        Args:
            request (Request): The HTTP request object containing headers and other metadata.
            filter_query (FilterParams): Query parameters used for filtering the data.
            Authorize (AuthJWT): Dependency for handling JWT-based authorization.
            db (Session): Database session dependency used to interact with the database.

        Returns:
            JSON response: Filtered orgsettings data or an error message in case of failure.
    """
    try:

        current_user_id, current_organization_id, language = authorize_endpoint(request,
            Authorize, include_usersettings=True
        )
        preferred_language = GLOBAL_LANGUAGES_MAP.get(language, "en")

        # Extract sessionid from headers
        sessionid = request.headers.get('DigiSessionID')
        print("sessionid", sessionid)

        # Use the utility function to extract RecId
        lock_and_add_key(table_name=filter_query.screen_name, organization_id = current_organization_id,user_id = current_user_id, sessionid = sessionid, lock_id = filter_query.lock_id)
       
        if filter_query.sort_by is None:
            filter_query.sort_by = "RecId,OrganizationId"
            filter_query.sort_by = filter_query.sort_by.split(",") if filter_query.sort_by else None

        # Fetch data based on current_organization_id and current_sub_organization_id
        Orgprofilepicture = get_filtered_data(db=db,
                                      model=STPOrganizationProfile,
                                      org_id=current_organization_id,
                                      user_id=current_user_id,
                                    **filter_query.model_dump(exclude={"lock_id","screen_name"}))
        return Orgprofilepicture
    
    except Exception as ex:
        errors,statuscode = handle_exception(ex,preferred_language)
        raise HTTPException(status_code=statuscode, detail={"message": errors})
    




@Orgprofilepicturerouter.patch("/profilepicture")
def profilepicture(profilepicture: PatchOrganisationProfilePicture, 
            db: Session = Depends(get_db),
            Authorize: AuthJWT = Depends()): # type: ignore
    try:
        # Authorize and Extract UserId, OrganizationId and SubOrganization from JWT token
        current_user_id, current_organization_id, language = authorize_endpoint(request,
            Authorize, include_usersettings=True
        )
        preferred_language = GLOBAL_LANGUAGES_MAP.get(language, "en")
        profilepicture_instance = fetch_records(db,STPOrganizationProfile,OrganizationId =current_organization_id)
        if profilepicture_instance:      
            # Update Organization fields
            
            update_record(model_instance=profilepicture_instance[0],
                            data = profilepicture.model_dump(exclude_unset=True),
                            user_id = current_user_id
                        )
            # Commit the transaction
            db.commit()
            success_message = (f"Organization{current_organization_id}  ProfilePicture has been successfully Updated").format(OrganizationId = current_organization_id )

        else:
            # Create an instance of the SQLAlchemy ORM model class using data from OrgProfilePictures
            create_record(db=db, model_class = STPOrganizationProfile, current_user_id = current_user_id,data = profilepicture.model_dump(exclude_unset=True),current_organization_id = current_organization_id)         
            # Commit the transaction
            db.commit()

            success_message = (f"Organization {current_organization_id} ProfilePicture has been successfully Created.").format(OrganizationId = current_organization_id )

        translated_message = translate_message(success_message, preferred_language)
        return JSONResponse(status_code=280,content={"detail": {"message": translated_message}})

    except Exception as ex:
        errors,statuscode = handle_exception(ex,preferred_language)
        raise HTTPException(status_code=statuscode, detail={"message": errors})




########################



orgproviderconnectionsettingsrouter = APIRouter()

@orgproviderconnectionsettingsrouter.get("/orgproviderconnectionsettings")
def orgproviderconnectionsettings(request: Request,
              filter_query: Annotated[FilterParams, Query()],
              Authorize: AuthJWT = Depends(),
              db:Session=Depends(get_db)
              ):  # type: ignore
    """
    TableName:`STPOrgProviderConnectionSettingsHeader`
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

        # Extract sessionid from headers
        sessionid = request.headers.get('DigiSessionID')
        print("sessionid", sessionid)

        # Use the utility function to extract RecId
        lock_and_add_key(table_name=filter_query.screen_name, organization_id = current_organization_id,user_id = current_user_id, sessionid = sessionid, lock_id = filter_query.lock_id)
       
        if filter_query.sort_by is None:
            filter_query.sort_by = "RecId,OrganizationId"
            filter_query.sort_by = filter_query.sort_by.split(",") if filter_query.sort_by else None

        # Fetch data based on current_organization_id and current_sub_organization_id
        Orgsettings = get_filtered_data(db=db,
                                      model=STPOrgProviderConnectionSettingsHeader,
                                      org_id=current_organization_id,
                                      user_id=current_user_id,
                                    **filter_query.model_dump(exclude={"lock_id","screen_name"}))
        return Orgsettings
    
    except Exception as ex:
        errors,statuscode = handle_exception(ex,preferred_language)
        raise HTTPException(status_code=statuscode, detail={"message": errors})
    

@orgproviderconnectionsettingsrouter.post("/orgproviderconnectionsettings")
def create_org_provider_connection_settings(
    items: List[OrgProviderConnectionSettingsCreate],
    db: Session = Depends(get_db),
    Authorize: AuthJWT = Depends()
):
    current_user_id = None

    try:
        # ----------------------------------------
        # 1. AUTHORIZE USER
        # ----------------------------------------
        current_user_id, current_organization_id, language = authorize_endpoint(request,
            Authorize, include_usersettings=True
        )
        preferred_language = GLOBAL_LANGUAGES_MAP.get(language, "en")

        # ----------------------------------------
        # 2. VALIDATE INPUT
        # ----------------------------------------
        if not items:
            raise HTTPException(status_code=400, detail={"message": "At least one item is required"})

        # ----------------------------------------
        # 3. FETCH ProviderId + SettingRecId FOR HEADER
        #    BASED ONLY ON THE FIRST KEY
        # ----------------------------------------
        header_setting_rec = (
            db.query(STPProviderConnectionSettings)
              .filter(STPProviderConnectionSettings.Key == items[0].Key)
              .first()
        )

        if not header_setting_rec:
            raise HTTPException(
                status_code=400,
                detail={"message": f"No provider setting found for key '{items[0].Key}'"}
            )

        provider_id = header_setting_rec.ProviderId   # <---- AUTO FETCHED

        # ----------------------------------------
        # 4. CREATE HEADER
        # ----------------------------------------
        header_data = {
            "ProviderConnectionSettingRefRecId": header_setting_rec.RecId,
            "IsPrimary": False,
            "WebHookURL": items[0].WebHookURL,
            "APIKey": items[0].APIKey
        }

        new_header = create_record(
            db=db,
            model_class=STPOrgProviderConnectionSettingsHeader,
            current_user_id=current_user_id,
            current_organization_id=current_organization_id,
            data=header_data
        )

        db.add(new_header)
        db.flush()

        # ----------------------------------------
        # 5. LINES + PAYLOAD JSON
        # ----------------------------------------
        line_ids = []
        payload_json = {}

        for item in items:

            # Lookup provider & RecId for EACH item.Key
            line_setting_rec = (
                db.query(STPProviderConnectionSettings)
                  .filter(STPProviderConnectionSettings.Key == item.Key)
                  .first()
            )

            if not line_setting_rec:
                raise HTTPException(
                    status_code=400,
                    detail={"message": f"No provider setting found for key '{item.Key}'"}
                )

            # insert line
            line_data = {
                "OrgProviderConnectionSettingsHeaderRefRecId": new_header.RecId,
                "Key": item.Key,
                "Value": item.Value,
                "IsEncripted": item.IsEncripted
            }

            new_line = create_record(
                db=db,
                model_class=STPOrgProviderConnectionSettingsLines,
                current_user_id=current_user_id,
                current_organization_id=current_organization_id,
                data=line_data
            )

            line_ids.append(new_line.RecId)

            # build JSON payload
            payload_json[item.Key] = item.Value

        db.flush()

        # ----------------------------------------
        # 6. INSERT INTO STPORGProviderConnectionDetails
        # ----------------------------------------
        details_data = {
            "payloadData": payload_json,
            "WebHookURL": items[0].WebHookURL,
            "CallbackURL": getattr(items[0], "CallbackURL", None),
            "WebHookSupport": True,
            "ProviderId": provider_id,     # <----- AUTO FETCHED
            "IsPrimary": False
        }

        new_details = create_record(
            db=db,
            model_class=STPORGProviderConnectionDetails,
            current_user_id=current_user_id,
            current_organization_id=current_organization_id,
            data=details_data
        )

        db.add(new_details)
        db.commit()

        success_message = "OrgProviderConnectionSettings Header created with Lines successfully"
        translated_message = translate_message(success_message, preferred_language)

        return JSONResponse(
            status_code=201,
            content={
                "detail": {
                    "message": translated_message,
                    "header_rec_id": new_header.RecId,
                    "line_rec_ids": line_ids
                }
            }
        )

    except Exception as ex:
        db.rollback()
        errors, statuscode = handle_exception(ex, preferred_language if current_user_id else "en")
        raise HTTPException(status_code=statuscode, detail={"message": errors})




##############################################



@orgproviderconnectionsettingsrouter.put("/orgproviderconnectionsettingsconnect")
def update_org_provider_connection_settings_primary(
    body: OrgProviderConnectionSettingsconnect,  # contains IsPrimary
    rec_id: int,  # current header
    ChannelId: str,  # channel to filter providers
    force_primary: bool = Query(False, description="Force override of existing primary"),
    db: Session = Depends(get_db),
    Authorize: AuthJWT = Depends()
):
    try:
        current_user_id, current_organization_id, language = authorize_endpoint(request,
            Authorize, include_usersettings=True
        )
        preferred_language = GLOBAL_LANGUAGES_MAP.get(language, "en")

        # 🔹 Check channel exists
        channel = db.query(STPChannels).filter(STPChannels.ChannelId == ChannelId).first()
        if not channel:
            raise HTTPException(status_code=404, detail="Channel not found")

        # 🔹 Fetch the current header
        current_header = db.query(STPOrgProviderConnectionSettingsHeader).filter(
            STPOrgProviderConnectionSettingsHeader.RecId == rec_id,
            STPOrgProviderConnectionSettingsHeader.OrganizationId == current_organization_id
        ).first()

        if not current_header:
            raise HTTPException(status_code=404, detail="Header not found")

        if body.IsPrimary:
            # 🔹 Check for existing primary in the same org & channel
            conflict_header = (
                db.query(STPOrgProviderConnectionSettingsHeader)
                .join(
                    STPProviderConnectionSettings,
                    STPOrgProviderConnectionSettingsHeader.ProviderConnectionSettingRefRecId
                    == STPProviderConnectionSettings.RecId
                )
                .join(
                    STPProvider,
                    STPProviderConnectionSettings.ProviderId == STPProvider.ProviderId
                )
                .filter(
                    STPOrgProviderConnectionSettingsHeader.OrganizationId == current_organization_id,
                    STPOrgProviderConnectionSettingsHeader.IsPrimary == True,
                    STPOrgProviderConnectionSettingsHeader.RecId != rec_id,
                    STPProvider.ChannelId == ChannelId
                )
                .first()
            )

            if conflict_header:
                if not force_primary:
                    # 🔹 Conflict, but force not set → 409
                    error_message = (
                        f"Another primary setting already exists "
                        f"(RecId={conflict_header.RecId}) for this organization/channel."
                    )
                    translated_message = translate_message(error_message, preferred_language)
                    return JSONResponse(
                        status_code=409,
                        content={
                            "detail": {
                                "message": translated_message,
                                "existing_primary_rec_id": conflict_header.RecId,
                                "rec_id": current_header.RecId,
                                "ChannelId": ChannelId,
                                "code": 409,
                            }
                        }
                    )
                else:
                    # 🔹 Force override → set existing primary false
                    conflict_header.IsPrimary = False

            # 🔹 Set current header as primary
            current_header.IsPrimary = True

        else:
            # just update current header to false
            current_header.IsPrimary = False

        db.commit()

        success_message = "OrgProviderConnectionSettings primary updated successfully"
        translated_message = translate_message(success_message, preferred_language)

        return JSONResponse(
            status_code=280,
            content={
                "detail": {
                    "message": translated_message,
                    "updated_rec_id": current_header.RecId,
                    "is_primary": current_header.IsPrimary
                }
            }
        )

    except Exception as ex:
        db.rollback()
        print("Error:", str(ex))
        errors, statuscode = handle_exception(ex, preferred_language)
        raise HTTPException(status_code=statuscode, detail={"message": errors})


##########################################################################################################



@orgproviderconnectionsettingsrouter.put("/orgproviderconnectionsettings")
def update_orgproviderconnectionsettings(
    rec_id: int,
    OrgProviderConnectionSettings: OrgProviderConnectionSettingsUpdate,
    force_primary: bool = Query(False, description="Force override of existing primary"),
    db: Session = Depends(get_db),
    Authorize: AuthJWT = Depends()
):
    try:
        # Authorize
        current_user_id, current_organization_id, language = authorize_endpoint(request,
            Authorize, include_usersettings=True
        )
        preferred_language = GLOBAL_LANGUAGES_MAP.get(language, "en")

        # Fetch existing record
        record = (
            db.query(STPOrgProviderConnectionSettingsHeader)
            .filter(
                STPOrgProviderConnectionSettingsHeader.RecId == rec_id,
                STPOrgProviderConnectionSettingsHeader.OrganizationId == current_organization_id
            )
            .first()
        )

        if not record:
            raise HTTPException(status_code=404, detail={"message": "Record not found"})

        # Prepare update data
        update_data = OrgProviderConnectionSettings.model_dump(exclude_unset=True)

        # Special handling for IsPrimary
        if "IsPrimary" in update_data and update_data["IsPrimary"] is True:
            existing_primary = (
                db.query(STPOrgProviderConnectionSettingsHeader)
                .filter(
                    STPOrgProviderConnectionSettingsHeader.OrganizationId == current_organization_id,
                    STPOrgProviderConnectionSettingsHeader.IsPrimary == True,
                    STPOrgProviderConnectionSettingsHeader.RecId != rec_id  # exclude current record
                )
                .first()
            )

            if existing_primary:
                if not force_primary:
                    error_message = "Another primary setting already exists. Use ?force_primary=true to override."
                    translated_message = translate_message(error_message, preferred_language)
                    raise JSONResponse(
                        status_code=409,
                        content={"detail": {"message": translated_message,
                                            "code": 409,
                                            "rec_id": existing_primary.RecId,}}
                    )

                else:
                    # Demote all other primaries
                    db.query(STPOrgProviderConnectionSettingsHeader).filter(
                        STPOrgProviderConnectionSettingsHeader.OrganizationId == current_organization_id,
                        STPOrgProviderConnectionSettingsHeader.IsPrimary == True,
                        STPOrgProviderConnectionSettingsHeader.RecId != rec_id
                    ).update({"IsPrimary": False}, synchronize_session=False)

        # Apply updates
        for field, value in update_data.items():
            setattr(record, field, value)

        record.ModifiedBy = current_user_id

        db.commit()


        success_message = "OrgProviderConnectionSetting updated successfully"
        translated_message = translate_message(success_message, preferred_language)
        return JSONResponse(
            status_code=280,
            content={"detail": {"message": translated_message}}
        )


    except Exception as ex:
        db.rollback()
        print("Error in update:", str(ex))
        errors, statuscode = handle_exception(ex, preferred_language)
        raise HTTPException(status_code=statuscode, detail={"message": errors})

    
######################################################################################################################################################

@orgproviderconnectionsettingsrouter.get("/orgproviderconnection")
def orgproviderconnection(
    request: Request,
    ChannelId: str,
    Authorize: AuthJWT = Depends(),
    db: Session = Depends(get_db),
):
    try:
        # Authorize user
        current_user_id, current_organization_id, language = authorize_endpoint(request,
            Authorize, include_usersettings=True
        )
        preferred_language = GLOBAL_LANGUAGES_MAP.get(language, "en")

        # Session ID (optional use)
        sessionid = request.headers.get("DigiSessionID")
        print("sessionid", sessionid)

        # Get channel (just to ensure it exists)
        channel = db.query(STPChannels).filter(STPChannels.ChannelId == ChannelId).first()
        if not channel:
            raise HTTPException(status_code=404, detail="Channel not found")

        # Query providers + org settings
        results = (
            db.query(
                STPProvider.ProviderId,
                STPProvider.Icon.label("ProviderIcon"),
                STPProvider.Name,
                STPProvider.WebHookSupport,
                STPOrgProviderConnectionSettingsHeader.RecId.label("OrgSettingRecId"),
                STPOrgProviderConnectionSettingsHeader.IsPrimary,
                STPOrgProviderConnectionSettingsHeader.APIKey,
                STPOrgProviderConnectionSettingsHeader.WebHookURL,
                STPOrgProviderConnectionSettingsHeader.IsActive.label("OrgIsActive"),
                STPProviderConnectionSettings.RecId.label("ConnectionSettingsRecId")
            )
            .join(
                STPProviderConnectionSettings,
                STPProvider.ProviderId == STPProviderConnectionSettings.ProviderId,
            )
            .outerjoin(
                STPOrgProviderConnectionSettingsHeader,
                (STPOrgProviderConnectionSettingsHeader.ProviderConnectionSettingRefRecId == STPProviderConnectionSettings.RecId)
                & (STPOrgProviderConnectionSettingsHeader.OrganizationId == current_organization_id),
            )
            .filter(STPProvider.ChannelId == ChannelId)
            .all()
        )

        # Filter out rows where ANY column is NULL
        data = []
        for row in results:
            print("row:", row)
            if None in [
                row.ProviderId,
                row.Name,
                row.WebHookURL,
                row.APIKey,
                row.WebHookSupport,
                row.OrgSettingRecId,
                row.IsPrimary,
                row.OrgIsActive,
                row.ConnectionSettingsRecId,
                ChannelId
            ]:
                continue  # skip this record entirely

            data.append({
                "ProviderId": row.ProviderId,
                "Name" : row.Name,
                "WebHookURL":row.WebHookURL,
                "APIKey":row.APIKey,
                "WebHookSupport":row.WebHookSupport,
                "ProviderIcon": bytes(row.ProviderIcon) if row.ProviderIcon else None,
                "OrgSettingRecId": row.OrgSettingRecId,
                "IsPrimary": row.IsPrimary,
                "OrgIsActive": row.OrgIsActive,
                "ConnectionSettingsRecId":row.ConnectionSettingsRecId,
                "ChannelId": ChannelId
            })

        return data

    except Exception as ex:
        print("129", str(ex))
        errors, statuscode = handle_exception(ex, preferred_language)
        raise HTTPException(status_code=statuscode, detail={"message": errors})

@orgproviderconnectionsettingsrouter.get("/orgproviderconnectionlines")
def orgproviderconnectionlines(request: Request,
              filter_query: Annotated[FilterParams, Query()],
              Authorize: AuthJWT = Depends(),
              db:Session=Depends(get_db)
              ):  # type: ignore
    """
    TableName:`STPOrgProviderConnectionSettingsLines`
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

        # Extract sessionid from headers
        sessionid = request.headers.get('DigiSessionID')
        print("sessionid", sessionid)

        # Use the utility function to extract RecId
        lock_and_add_key(table_name=filter_query.screen_name, organization_id = current_organization_id,user_id = current_user_id, sessionid = sessionid, lock_id = filter_query.lock_id)
       
        if filter_query.sort_by is None:
            filter_query.sort_by = "RecId,OrganizationId"
            filter_query.sort_by = filter_query.sort_by.split(",") if filter_query.sort_by else None

        # Fetch data based on current_organization_id and current_sub_organization_id
        Orgsettings = get_filtered_data(db=db,
                                      model=STPOrgProviderConnectionSettingsLines,
                                      org_id=current_organization_id,
                                      user_id=current_user_id,
                                    **filter_query.model_dump(exclude={"lock_id","screen_name"}))
        return Orgsettings
    
    except Exception as ex:
        print("129", str(ex))
        errors,statuscode = handle_exception(ex,preferred_language)
        raise HTTPException(status_code=statuscode, detail={"message": errors})
    

#################################################





@orgproviderconnectionsettingsrouter.put("/orgproviderconnectionlines")
def update_orgproviderconnectionlines(
    request: Request,
    orgproviderconnectionlines: List[OrgProviderConnectionSettingsLineUpdate], 
    db: Session = Depends(get_db),
    Authorize: AuthJWT = Depends()
): 
    try:
        # 🔐 Authorize User
        current_user_id, current_organization_id, language = authorize_endpoint(request,
            Authorize, include_usersettings=True
        )
        preferred_language = GLOBAL_LANGUAGES_MAP.get(language, "en")

        sessionid = request.headers.get("DigiSessionID")

        updated_records = []
        header_rec_id = None   # We will capture this from the first line

        # ----------------------------------------
        # 1. UPDATE LINE RECORDS
        # ----------------------------------------
        for line in orgproviderconnectionlines:
            if not line.RecId:
                raise HTTPException(status_code=400, detail="RecId is required for update")
            existing_record = fetch_records(db, STPOrgProviderConnectionSettingsLines, RecId=line.RecId)
            if not existing_record:
                error_message = f"OrgProviderConnectionLine with RecId {line.RecId} not found"
                raise HTTPException(status_code=404, detail={"message": error_message})
            
            existing_line = existing_record[0]

            # Get header_reference_recid from first line
            if header_rec_id is None:
                header_rec_id = existing_line.OrgProviderConnectionSettingsHeaderRefRecId

            # Lock
            lock_and_add_key(
                table_name="STPOrgProviderConnectionSettingsLines",
                organization_id=current_organization_id,
                user_id=current_user_id,
                sessionid=sessionid,
                lock_id=line.RecId
            )

            # Update
            update_record(
                model_instance=existing_line,
                data=line.model_dump(exclude_unset=True)
            )

            updated_records.append(line.RecId)

            # Release lock
            release_lock(
                table_name="STPOrgProviderConnectionSettingsLines",
                organization_id=current_organization_id,
                lock_id=line.RecId,
                sessionid=sessionid
            )

        # ----------------------------------------
        # 2. REBUILD PAYLOAD JSON FROM ALL LINES
        # ----------------------------------------
        all_lines = db.query(STPOrgProviderConnectionSettingsLines).filter(
            STPOrgProviderConnectionSettingsLines.OrgProviderConnectionSettingsHeaderRefRecId == header_rec_id
        ).all()

        payload_json = {line.Key: line.Value for line in all_lines}

        # ----------------------------------------
        # 3. FETCH HEADER (for WebHookURL, ProviderId etc.)
        # ----------------------------------------
        header = db.query(STPOrgProviderConnectionSettingsHeader).filter(
            STPOrgProviderConnectionSettingsHeader.RecId == header_rec_id
        ).first()

        if not header:
            raise HTTPException(status_code=404, detail={"message": "Header not found"})

        # Fetch ProviderId from settings table again
        provider_setting_row = db.query(STPProviderConnectionSettings).filter(
            STPProviderConnectionSettings.RecId == header.ProviderConnectionSettingRefRecId
        ).first()

        provider_id = provider_setting_row.ProviderId
        print("provider_id",provider_id)

        # ----------------------------------------
        # 4. UPDATE STPORGProviderConnectionDetails
        # ----------------------------------------
        details = db.query(STPORGProviderConnectionDetails).filter(
            STPORGProviderConnectionDetails.ProviderId == provider_id,
            STPORGProviderConnectionDetails.OrganizationId == current_organization_id
        ).first()

        if not details:
            raise HTTPException(status_code=404, detail={"message": "Provider connection details not found"})
        
        print("payload_json",payload_json)

        details.payloadData = payload_json
        details.WebHookURL = header.WebHookURL
        details.ModifiedBy = current_user_id

        db.add(details)

        # ----------------------------------------
        # 5. COMMIT EVERYTHING
        # ----------------------------------------
        db.commit()

        success_message = (
            f"{len(updated_records)} OrgProviderConnectionLines updated successfully & details refreshed"
        )
        translated_message = translate_message(success_message, preferred_language)

        return JSONResponse(
            status_code=280,
            content={
                "detail": {
                    "message": translated_message,
                    "updated_rec_ids": updated_records,
                    "header_rec_id": header_rec_id,
                    "details_rec_id": details.RecId
                }
            }
        )

    except Exception as ex:
        db.rollback()
        errors, statuscode = handle_exception(ex, preferred_language)
        raise HTTPException(status_code=statuscode, detail={"message": errors})

#####################################################################################################


orgtemplatesrouter = APIRouter()

@orgtemplatesrouter.get("/orgtemplates")
def orgtemplates(request: Request,
              filter_query: Annotated[FilterParams, Query()],
              Authorize: AuthJWT = Depends(),
              db:Session=Depends(get_db)
              ):  # type: ignore
    """
    TableName:`STPOrgTemplates`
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
            filter_query.sort_by = "RecId","OrganizationId"
            filter_query.sort_by = filter_query.sort_by.split(",") if filter_query.sort_by else None
           
        # Fetch filtered organization data based on the current organizationId.
        users = get_filtered_data(
            db=db,
            model=STPOrgTemplates,
            **filter_query.model_dump(exclude={"lock_id", "screen_name"})
        )
        
        # Return the fetcheduser data
        return users
   
    except Exception as ex:
        print("129", str(ex))
        errors,statuscode = handle_exception(ex,preferred_language)
        raise HTTPException(status_code=statuscode, detail={"message": errors})
    


@orgtemplatesrouter.post("/orgtemplates")
def orgtemplates(orgtemplates:OrgTemplatesCreate, 
             db: Session = Depends(get_db),
             Authorize: AuthJWT = Depends()): # type: ignore
    try:
        # Authorize and Extract UserId, OrganizationId and  from JWT token
        current_user_id, current_organization_id, language = authorize_endpoint(request,
            Authorize, include_usersettings=True
        )
        preferred_language = GLOBAL_LANGUAGES_MAP.get(language, "en")

        # Create an instance of the SQLAlchemy ORM model class using data from OrgLogos
        create_record(db=db, model_class = STPOrgTemplates, current_user_id = current_user_id,current_organization_id = current_organization_id,data = orgtemplates.model_dump(exclude_unset=True))         
        
        # Commit the transaction
        db.commit()

        # Safe formatting of OrgId in the success message
        success_message = ("OrgTemplates's created Successfully")
        translated_message = translate_message(success_message, preferred_language)
        return JSONResponse(status_code=CreationRecord.code,content={"detail": {"message": translated_message}})

    except Exception as ex:
        errors,statuscode = handle_exception(ex,preferred_language)
        raise HTTPException(status_code=statuscode, detail={"message": errors})


@orgtemplatesrouter.put("/orgtemplates")
def orgtemplates(request:Request,
                  orgtemplates: OrgTemplatesUpdate, 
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

        existing_provider = fetch_records(db,STPOrgTemplates, RecId=RecId)

        if existing_provider is None:
            error_message = ("OrgTemplates with RecId {RecId} Not found").format(RecId=RecId)
            raise HTTPException(status_code=NotFoundError.code, detail=error_message)

        # Extract sessionid from headers
        sessionid = request.headers.get('DigiSessionID')
        print("sessionid", sessionid)

        lock_and_add_key(table_name=screen_name, organization_id = current_organization_id,user_id = current_user_id, sessionid = sessionid, lock_id = RecId)
        org = update_record(model_instance=existing_provider[0],
                         data = orgtemplates.model_dump(exclude_unset=True),
                    )
        db.commit()
        release_lock(table_name = screen_name, organization_id=current_organization_id, lock_id = RecId, sessionid = sessionid)

        success_message = (f"OrgTemplates is updated Successfully")
        translated_message = translate_message(success_message, preferred_language)
        return JSONResponse(status_code=280,content={"detail": {"message": translated_message}})
   
    
    except Exception as ex:
        errors,statuscode = handle_exception(ex,preferred_language)
        raise HTTPException(status_code=statuscode, detail={"message": errors})


@orgtemplatesrouter.delete("/orgtemplates")
def orgtemplates(RecId: int = Query(..., description="Provide RecId to delete the Org Logo"), 
             db: Session = Depends(get_db), 
             Authorize: AuthJWT = Depends()): # type: ignore
    try:
        # Authorize and Extract UserId, OrganizationId and  from JWT token
        current_user_id, current_organization_id, language = authorize_endpoint(request,
            Authorize, include_usersettings=True
        )
        preferred_language = GLOBAL_LANGUAGES_MAP.get(language, "en")

        # Update the IsActive field to False
        deactivate_record(model=STPOrgTemplates, recid=RecId,user_id=current_user_id,db=db)
        db.commit()
        
        success_message = (f"OrgTemplates has been marked inactive.")
        translated_message = translate_message(success_message, preferred_language)
        return JSONResponse(status_code=204,content={"detail": {"message": translated_message}})

    except Exception as ex:
        errors,statuscode = handle_exception(ex,preferred_language)
        raise HTTPException(status_code=statuscode, detail={"message": errors})
    


##########################################################################################





