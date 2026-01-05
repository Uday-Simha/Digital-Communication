

from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from api.v1.Authentication.authhelper import authorize_endpoint
from common.crud_helpers import FilterParams, create_record, deactivate_record, fetch_records, update_record
from common.exception.errors import CreationRecord, NotFoundError
from common.locking import lock_and_add_key, release_lock
from error_handling import handle_exception, translate_message
from middleware.Rolebased_Middleware import GLOBAL_LANGUAGES_MAP, get_db
from models.transaction_models import STPTemplates
from fastapi_jwt_auth_md import AuthJWT

from multipleobjectfilter.filtrationdata import get_filtered_data
from schemas.template import TemplatesCreate, TemplatesUpdate

templatesrouter = APIRouter()

@templatesrouter.get("/templates")
def templates(request: Request,
              filter_query: Annotated[FilterParams, Query()],
              Authorize: AuthJWT = Depends(),
              db:Session=Depends(get_db)
              ):  # type: ignore
    """
    TableName:`STPtemplates`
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
            model=STPTemplates,
            **filter_query.model_dump(exclude={"lock_id", "screen_name"})
        )
        
        # Return the fetcheduser data
        return users
   
    except Exception as ex:
        print("129", str(ex))
        errors,statuscode = handle_exception(ex,preferred_language)
        raise HTTPException(status_code=statuscode, detail={"message": errors})
    


@templatesrouter.post("/templates")
def templates(templates:TemplatesCreate, 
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
        create_record(db=db, model_class = STPTemplates, current_user_id = current_user_id,data = templates.model_dump(exclude_unset=True))         
        
        # Commit the transaction
        db.commit()

        # Safe formatting of OrgId in the success message
        success_message = ("Templates created Successfully")
        translated_message = translate_message(success_message, preferred_language)
        return JSONResponse(status_code=CreationRecord.code,content={"detail": {"message": translated_message}})

    except Exception as ex:
        errors,statuscode = handle_exception(ex,preferred_language)
        raise HTTPException(status_code=statuscode, detail={"message": errors})


@templatesrouter.put("/templates")
def templates(request:Request,
                  templates: TemplatesUpdate, 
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

        existing_provider = fetch_records(db,STPTemplates, RecId=RecId)

        if existing_provider is None:
            error_message = ("Templates with RecId {RecId} Not found").format(RecId=RecId)
            raise HTTPException(status_code=NotFoundError.code, detail=error_message)

        # Extract sessionid from headers
        sessionid = request.headers.get('DigiSessionID')
        print("sessionid", sessionid)

        lock_and_add_key(table_name=screen_name, organization_id = current_organization_id,user_id = current_user_id, sessionid = sessionid, lock_id = RecId)
        org = update_record(model_instance=existing_provider[0],
                         data = templates.model_dump(exclude_unset=True),
                    )
        db.commit()
        release_lock(table_name = screen_name, organization_id=current_organization_id, lock_id = RecId, sessionid = sessionid)

        success_message = (f"Templates is updated Successfully")
        translated_message = translate_message(success_message, preferred_language)
        return JSONResponse(status_code=280,content={"detail": {"message": translated_message}})
   
    
    except Exception as ex:
        errors,statuscode = handle_exception(ex,preferred_language)
        raise HTTPException(status_code=statuscode, detail={"message": errors})


@templatesrouter.delete("/templates")
def templates(RecId: int = Query(..., description="Provide RecId to delete the Org Logo"), 
             db: Session = Depends(get_db), 
             Authorize: AuthJWT = Depends()): # type: ignore
    try:
        # Authorize and Extract UserId, OrganizationId and  from JWT token
        current_user_id, current_organization_id, language = authorize_endpoint(request,
            Authorize, include_usersettings=True
        )
        preferred_language = GLOBAL_LANGUAGES_MAP.get(language, "en")

        # Update the IsActive field to False
        deactivate_record(model=STPTemplates, recid=RecId,user_id=current_user_id,db=db)
        db.commit()
        
        success_message = (f"Templates has been marked inactive.")
        translated_message = translate_message(success_message, preferred_language)
        return JSONResponse(status_code=204,content={"detail": {"message": translated_message}})

    except Exception as ex:
        errors,statuscode = handle_exception(ex,preferred_language)
        raise HTTPException(status_code=statuscode, detail={"message": errors})