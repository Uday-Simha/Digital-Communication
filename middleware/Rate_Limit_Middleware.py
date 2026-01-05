from datetime import datetime,timedelta, timezone
from fastapi import Request
from fastapi.responses import JSONResponse
from fastapi_jwt_auth_md import AuthJWT
from sqlalchemy import  func
from common.dates import make_naive
from common.exception.errors import exception_errors
from database.db_psql import SessionLocal1
from models.transaction_models import SYSUsersList
from models.saas_models import RateLimitLogs
from models.saas_models import RateLimitSettings
from starlette.middleware.base import BaseHTTPMiddleware,RequestResponseEndpoint
from contextlib import contextmanager

# Context manager to handle session lifecycle
@contextmanager
def catlog_db():
    db1 = SessionLocal1()
    try:
        yield db1
    finally:
        db1.close()

class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app):
        super().__init__(app)
 
    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint):
        try:
            # Check if a valid JWT token is provided in the request headers
            Authorize = AuthJWT(request)
            # db1 = SessionLocal1()
            with catlog_db() as db1:
                try:
                    Authorize.jwt_required()
                    raw_jwt = Authorize.get_raw_jwt()
    
                    OrgId = raw_jwt.get("OrganizationId")
                    UserId = Authorize.get_jwt_subject()

                except Exception as ex:
                    return await call_next(request)
    
                if OrgId is not None:
                    http_method = request.method
                    endpoint = request.url.path + http_method # Get the endpoint from the request URL
    
                    # Check if the endpoint is present in the rate limit settings table
                    rate_limit_setting_endpoint = db1.query(RateLimitSettings).filter(
                        RateLimitSettings.EndpointId == endpoint
                    ).first()
    
                    if rate_limit_setting_endpoint is None:
                        # If endpoint is not found, skip rate limit check
                        response = await call_next(request)
                        return response
    
                    # Try to get user-specific rate limit settings for the organization and endpoint
                    rate_limit_setting = db1.query(RateLimitSettings).filter(
                        RateLimitSettings.UserId == UserId,
                        RateLimitSettings.OrgId == OrgId,
                        RateLimitSettings.EndpointId == endpoint,
                        RateLimitSettings.LimitType == "User"
                    ).first()
            
                    if rate_limit_setting:
                        limit_value = rate_limit_setting.Limit
                        time_period = rate_limit_setting.Period
                        limit_type = rate_limit_setting.LimitType
                    else:
                        http_method = request.method
                        endpoint = request.url.path + http_method  # Get the endpoint from the request URL
    
                        # Check if the endpoint is present in the rate limit settings table for the user
                        rate_limit_setting_endpoint = db1.query(RateLimitSettings).filter(
                            RateLimitSettings.UserId == None,
                            RateLimitSettings.OrgId == OrgId,
                            RateLimitSettings.EndpointId == endpoint
                        ).first()
    
                        if rate_limit_setting_endpoint is None:
                            # If endpoint is not found for the user, skip rate limit check
                            response = await call_next(request)
                            return response
    
                        # If user-specific settings not found, try to get organization-wide settings for the endpoint
                        rate_limit_setting_org_endpoint = db1.query(RateLimitSettings).filter(
                            RateLimitSettings.UserId == None,
                            RateLimitSettings.OrgId == OrgId,
                            RateLimitSettings.EndpointId == endpoint,
                            RateLimitSettings.LimitType == "User"
                        ).first()
    
                        if rate_limit_setting_org_endpoint:
                            limit_value = rate_limit_setting_org_endpoint.Limit
                            time_period = rate_limit_setting_org_endpoint.Period
                            limit_type = rate_limit_setting_org_endpoint.LimitType
                        
                        else:
                            http_method = request.method
                            endpoint = request.url.path + http_method # Get the endpoint from the request URL
    
                            # Check if the endpoint is present in the rate limit settings table
                            rate_limit_setting_endpoint = db1.query(RateLimitSettings).filter(
                                RateLimitSettings.EndpointId == endpoint
                            ).first()
    
                            if rate_limit_setting_endpoint is None:
                                # If endpoint is not found, skip rate limit check
                                response = await call_next(request)
                                return response
    
                            # If user-specific settings not found, try to get organization-wide settings
                            rate_limit_setting_org = db1.query(RateLimitSettings).filter(
                                RateLimitSettings.OrgId == OrgId,
                                RateLimitSettings.EndpointId == endpoint,
                                RateLimitSettings.LimitType == "Organization"
                            ).first()
    
                            if rate_limit_setting_org:
                                limit_value = rate_limit_setting_org.Limit
                                time_period = rate_limit_setting_org.Period
                                limit_type = rate_limit_setting_org.LimitType
                    
                    test_datetime = datetime.now()
                    gmt_current_time = datetime.now(timezone.utc)
                    period_timedelta = timedelta(seconds=time_period)
                    current_time = make_naive(gmt_current_time)
                    print("current_time",current_time,test_datetime)
                    
                    # User with UserId
                    if limit_type == "User" and rate_limit_setting is not None:
                        count_requests = db1.query(func.count(RateLimitLogs.RecId)).filter(
                            RateLimitLogs.UserId == UserId,
                            RateLimitLogs.OrganizationId == OrgId,
                            RateLimitLogs.APIRoute == endpoint,
                            RateLimitLogs.DateTime <= current_time,
                            RateLimitLogs.DateTime >= (current_time - period_timedelta)
                        ).scalar()
                        # test_datetime = datetime.now()
                        # gmt_current_time = datetime.now(timezone.utc)
                        # period_timedelta = timedelta(seconds=time_period)
                        # current_time = make_naive(gmt_current_time)
                        # print("current_time",current_time,test_datetime)
                        print("User with UserId",count_requests)
                        if count_requests >= limit_value:
                            error_message = "Rate limit exceeded"
                            return JSONResponse(status_code=429, content={"detail": error_message})

                    # User without UserId
                    elif limit_type == "User":
                        db = request.state.db_connection   # Check Once At Running Time
                        count_users = db.query(func.count(SYSUsersList.UserId)).filter(
                            SYSUsersList.OrganizationId == OrgId).scalar()
                        
                        final_limit = count_users * limit_value
                        
                        count_requests = db1.query(func.count(RateLimitLogs.RecId)).filter(
                            RateLimitLogs.OrganizationId == OrgId,
                            RateLimitLogs.APIRoute == endpoint,
                            RateLimitLogs.DateTime <= current_time,
                            RateLimitLogs.DateTime >= (current_time - period_timedelta)
                        ).scalar()
    
                        print("User with no UserId",count_requests)
                        print("final limit:",final_limit)
                        if count_requests >= final_limit:
                            error_message = "Rate limit exceeded"
                            return JSONResponse(status_code=429, content={"detail": error_message})

                    # Organization with OrganizationId
                    if limit_type == "Organization":
                        count_requests = db1.query(func.count(RateLimitLogs.RecId)).filter(
                            RateLimitLogs.OrganizationId == OrgId,
                            RateLimitLogs.APIRoute == endpoint,
                            RateLimitLogs.DateTime <= current_time,
                            RateLimitLogs.DateTime >= (current_time - period_timedelta)
                        ).scalar()
                    
                        print("organization with OrganizationId",count_requests)
                        if count_requests >= limit_value:
                            error_message = "Rate limit exceeded"
                            return JSONResponse(status_code=429, content={"detail": error_message})
    
                response = await call_next(request)
                return response
 
        except Exception as ex:
            exception_errors(ex)