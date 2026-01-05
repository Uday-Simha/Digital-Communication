from typing import Annotated
from api.v1.Authentication.auth import flexible_auth
from api.v1.Authentication.authhelper import authorize_endpoint
from database.db_psql import catlog_db
from error_handling import handle_exception
from common.crud_helpers import FilterParams
from middleware.Rolebased_Middleware import GLOBAL_LANGUAGES_MAP, get_db
from multipleobjectfilter.filtrationdata import get_redis_filtered_data
from fastapi import APIRouter, Depends, HTTPException, Request, Query
from models.transaction_models import  STPGlobalLanguages,STPTimezones,  STPCountries, STPStates
from fastapi_jwt_auth_md import AuthJWT

from sqlalchemy.orm import Session


GlobalMastersrouter = APIRouter()


@GlobalMastersrouter.get("/states")
def States(
    request: Request,
    filter_query: Annotated[FilterParams, Query()],
     Authorize: AuthJWT = Depends(),
    db:Session=Depends(get_db)
): 
    """
    API endpoint to fetch organization data based on user access and filter parameters.

    Table name: `STPStates`
    
    Args:
        request (Request): The HTTP request object containing headers and other metadata.
        filter_query (FilterParams): Query parameters used for filtering the data.
        Authorize (AuthJWT): Dependency for handling JWT-based authorization.
        db (Session): Database session dependency used to interact with the database.

    Returns:
        JSON response: Filtered organization data or an error message in case of failure.
    """
    try:
       # Authorize and Extract UserId, OrganizationId and SubOrganization from JWT token
        current_user_id, current_organization_id, language = authorize_endpoint(request,
            Authorize, include_usersettings=True
        )
        preferred_language = GLOBAL_LANGUAGES_MAP.get(language, "en")
        # Extract sessionid from headers
        sessionid = request.headers.get('DigiSessionID')
        print("sessionid", sessionid)
        
        if filter_query.sort_by is None:
            filter_query.sort_by = "StateId"
            filter_query.sort_by = filter_query.sort_by.split(",") if filter_query.sort_by else None
            
        # Fetch data based on current_organization_id and current_sub_organization_id
        states = get_redis_filtered_data(
            db=db, 
            model=STPStates,
            user_id=current_user_id,
            **filter_query.model_dump(exclude={"lock_id","screen_name"})
        )
        return states
    
    except Exception as ex:
        errors,statuscode = handle_exception(ex,preferred_language)
        raise HTTPException(status_code=statuscode, detail={"message": errors})


@GlobalMastersrouter.get("/timezones")
def Timezones(
    request: Request,
    filter_query: Annotated[FilterParams, Query()],
     Authorize: AuthJWT = Depends(),
    db:Session=Depends(get_db)
): # type: ignore
    """
    API endpoint to fetch organization data based on user access and filter parameters.

    Table name: `STPTimezones`
    
    Args:
        request (Request): The HTTP request object containing headers and other metadata.
        filter_query (FilterParams): Query parameters used for filtering the data.
        Authorize (AuthJWT): Dependency for handling JWT-based authorization.
        db (Session): Database session dependency used to interact with the database.

    Returns:
        JSON response: Filtered organization data or an error message in case of failure.
    """
    try:
        # Authorize and Extract UserId, OrganizationId and SubOrganization from JWT token
        current_user_id, current_organization_id, language = authorize_endpoint(request,
            Authorize, include_usersettings=True
        )
        preferred_language = GLOBAL_LANGUAGES_MAP.get(language, "en")
        
        if filter_query.sort_by is None:
            filter_query.sort_by = "TimezoneId"
            filter_query.sort_by = filter_query.sort_by.split(",") if filter_query.sort_by else None
            
        # Fetch data based on current_organization_id and current_sub_organization_id
        timezones = get_redis_filtered_data(
            db=db, 
            model=STPTimezones, 
            user_id=current_user_id,
            **filter_query.model_dump(exclude={"lock_id","screen_name"})
        )
        return timezones
    
    except Exception as ex:
        errors,statuscode = handle_exception(ex,preferred_language)
        raise HTTPException(status_code=statuscode, detail={"message": errors})






@GlobalMastersrouter.get("/countriestrans")
def Countries(
    request: Request,
    filter_query: Annotated[FilterParams, Query()],
    Authorize: AuthJWT = Depends(),
    db: Session = Depends(get_db)
):
    """
    API endpoint to fetch organization data based on user access and filter parameters.
    """


    try:
        # Authorize and Extract UserId, OrganizationId and Language from JWT token
        current_user_id, current_organization_id, language = authorize_endpoint(request,
            Authorize, include_usersettings=True
        )
        preferred_language = GLOBAL_LANGUAGES_MAP.get(language, "en")


        if filter_query.sort_by is None:
            filter_query.sort_by = "CountryId"
            filter_query.sort_by = filter_query.sort_by.split(",") if filter_query.sort_by else None

        # Fetch data
        countries = get_redis_filtered_data(
            db=db,
            model=STPCountries,
            user_id=current_user_id,
            **filter_query.model_dump(exclude={"lock_id","screen_name"})
        )
        return countries

    except Exception as ex:
        errors, statuscode = handle_exception(ex, preferred_language)
        print("jai bhima", str(ex))
        raise HTTPException(status_code=statuscode, detail={"message": errors})

    
@GlobalMastersrouter.get("/countries")
def Countries(
    request: Request,
    filter_query: Annotated[FilterParams, Query()],
    auth=Depends(flexible_auth),
    db: Session = Depends(catlog_db) 
):
    """
    API endpoint to fetch organization data based on user access and filter parameters.

    Table name: `STPCountries`
    
    Args:
        request (Request): The HTTP request object containing headers and other metadata.
        filter_query (FilterParams): Query parameters used for filtering the data.
        Authorize (AuthJWT): Dependency for handling JWT-based authorization.
        db (Session): Database session dependency used to interact with the database.

    Returns:
        JSON response: Filtered organization data or an error message in case of failure.
    """
    try:
       # Authorize and Extract UserId, OrganizationId and SubOrganization from JWT token
        print("des",request.headers)
        current_user_id = auth["user_id"]
        user_obj = auth.get("user")  # Only available if API key auth
        sessionid = request.headers.get("DigiSessionID")
        print("auth_type:", auth["auth_type"], "user_id:", current_user_id)
        print("sessionid:", sessionid)
        sessionid = request.headers.get('DigiSessionID')
        print("sessionid", sessionid)
        preferred_language = "en" #GLOBAL_LANGUAGES_MAP.get(language, "en")

        if filter_query.sort_by is None:
            filter_query.sort_by = "CountryId"
            filter_query.sort_by = filter_query.sort_by.split(",") if filter_query.sort_by else None
            
        # Fetch data based on current_organization_id and current_sub_organization_id
        countries = get_redis_filtered_data(
            db=db, 
            model=STPCountries, 
            user_id=current_user_id,
            **filter_query.model_dump(exclude={"lock_id","screen_name"})
        )
        return countries
    
    except Exception as ex:
        errors,statuscode = handle_exception(ex,preferred_language)
        print("jai bhima",str(ex))
        raise HTTPException(status_code=statuscode, detail={"message": errors})




@GlobalMastersrouter.get("/globallanguages")
def Languageglobal(
    request: Request,
    filter_query: Annotated[FilterParams, Query()],
     Authorize: AuthJWT = Depends(),
    db:Session=Depends(get_db)
): 
    """
    API endpoint to fetch organization data based on user access and filter parameters.

    Table name: `STPGlobalLanguages`
    
    Args:
        request (Request): The HTTP request object containing headers and other metadata.
        filter_query (FilterParams): Query parameters used for filtering the data.
        Authorize (AuthJWT): Dependency for handling JWT-based authorization.
        db (Session): Database session dependency used to interact with the database.

    Returns:
        JSON response: Filtered organization data or an error message in case of failure.
    """
    try:
        # Authorize and Extract UserId, OrganizationId and SubOrganization from JWT token
        current_user_id, current_organization_id, language = authorize_endpoint(request,
            Authorize, include_usersettings=True
        )
        preferred_language = GLOBAL_LANGUAGES_MAP.get(language, "en")
        
        if filter_query.sort_by is None:
            filter_query.sort_by = "LanguageId"
            filter_query.sort_by = filter_query.sort_by.split(",") if filter_query.sort_by else None
            
        # Fetch data based on current_organization_id and current_sub_organization_id
        globallanguages = get_redis_filtered_data(
            db=db, 
            model=STPGlobalLanguages, 
            user_id=current_user_id,
            **filter_query.model_dump(exclude={"lock_id","screen_name"})
        )
        return globallanguages
    
    except Exception as ex:
        errors,statuscode = handle_exception(ex,preferred_language)
        raise HTTPException(status_code=statuscode, detail={"message": errors})




