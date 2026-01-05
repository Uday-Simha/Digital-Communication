from datetime import datetime
import hashlib
import secrets
import traceback
from sqlalchemy.exc import IntegrityError
from fastapi.responses import JSONResponse
from sqlalchemy import func, not_
from api.v1.Authentication.authhelper import  create_environment_and_mappings, register_new_user, reset_password, sign_up_set_password,login
from common.emailvalidation import validate_emails
from common.enums import TourStatus, UserStatus, Userrole
from common.exception.errors import NotFoundError, RequestError, exception_errors
from fastapi import APIRouter, BackgroundTasks, HTTPException, Query, Request, Response, status, Depends
from sqlalchemy.orm import Session
from common.phone_number_validation import validate_phones
from database.db_psql import catlog_db, get_async_session1
from models.saasdb_models import STPActivityLogs, STPTenant, STPTrialTenants, STPUsers
from models.transaction_models import STPOrganization, STPUsersList
from schemas.signup import Login, SignUpUsers, Tenant, TrialTenants
from sqlalchemy.ext.asyncio import  AsyncSession
from fastapi_jwt_auth_md import AuthJWT


SignUprouter = APIRouter()


@SignUprouter.put("/signuppassword")
async def sign_up_password(token: str, email: str, new_password: str, db: Session = Depends(catlog_db)):
    try:
        current_datetime = datetime.now()

        existing_user = db.query(STPUsers).filter(STPUsers.Email == email).first()

         # Check user status
        if existing_user.UserStatus == UserStatus.PasswordReset or existing_user.UserStatus == UserStatus.Registered:
            raise HTTPException(status_code=409, detail="User is already registered please go back to login .")

        result = sign_up_set_password(db, token, email, new_password, current_datetime,True)
    
        return JSONResponse(status_code=280,content={"detail": {"message": result}})
    except Exception as ex:
        # Handle unauthorized access by raising an HTTPException
        exception_errors(ex)




@SignUprouter.post("/login/")
async def login_route(login_request: Login, request: Request, db: AsyncSession = Depends(get_async_session1), Authorize: AuthJWT = Depends()):
    try:
        result = await login(db, login_request, request, Authorize)
        return JSONResponse(status_code=status.HTTP_201_CREATED, content=result)
    
    except Exception as ex:
        print("Traceback:",traceback.format_exc())
        # Handle unauthorized access by raising an HTTPException
        exception_errors(ex)




@SignUprouter.put("/resetpassword")
async def reset_password_route(token: str, email: str, new_password: str,db: Session = Depends(catlog_db)): # type: ignore
    try:
        current_datetime = datetime.utcnow()

        existing_user = db.query(STPUsers).filter(STPUsers.Email == email).first()

         # Check user status
        if existing_user.UserStatus == UserStatus.PasswordReset or existing_user.UserStatus == UserStatus.Registered:
            raise HTTPException(status_code=409, detail="User is already registered please go back to login .")
        print("g kumar")
        result = reset_password(db, token, email, new_password, current_datetime)
        return result

    except Exception as ex:
        print("jamuu",str(ex))
        # Handle unauthorized access by raising an HTTPException
        exception_errors(ex)


def hash_api_key(api_key: str) -> str:
    return hashlib.sha256(api_key.encode()).hexdigest()

def generate_api_key() -> str:
    return f"xkeydigi-{secrets.token_urlsafe(32)}{secrets.token_urlsafe(32)}-{secrets.token_urlsafe(16)}"


async def flexible_auth(
    request: Request,
    Authorize: AuthJWT = Depends(),
    db: Session = Depends(catlog_db)
):
    try:
        print("des",request.headers)
        print("⚡ JWT check")
        Authorize.jwt_required()
        return {
            "auth_type": "jwt",
            "user_id": Authorize.get_jwt_subject()
        }
    except Exception as jwt_err:
        print("❌ JWT failed:", jwt_err)

    api_key = request.headers.get("API-key")
    print("🔑 API-key received:", api_key)
    if not api_key:
        raise HTTPException(status_code=403, detail="No authentication provided")

    hashed_key = hash_api_key(api_key)
    print("🔐 Hashed API key:", hashed_key)

    user_log = db.query(STPActivityLogs).filter(STPActivityLogs.JWTToken == hashed_key).first()
    print("👤 User Log:", user_log)

    if not user_log:
        raise HTTPException(status_code=403, detail="Invalid or Inactive API key")

    return {
        "auth_type": "api_key",
        "user_id": user_log.UserId,
        "user": user_log
    }

@SignUprouter.post("/createtenant/")
def create_tenant(
    tenant: TrialTenants,
    response: Response,
    request: Request,
    db: Session = Depends(catlog_db),
    background_tasks: BackgroundTasks = BackgroundTasks(),
    auth=Depends(flexible_auth),
):
    try:
        print("Creating new tenant...")
        user_ip = request.client.host

        # Step 1: Insert into STPTrialTenants
        trial_data = tenant.dict(exclude_unset=True)
        trial_data["TenantStatus"] = "Active"
        trial_tenant = STPTrialTenants(**trial_data)
        db.add(trial_tenant)
        db.flush()  # to get TenantId
        db.refresh(trial_tenant)

        # Step 2: Reuse trial tenant data to insert into STPTenant
        full_tenant_data = {
            key: value
            for key, value in trial_data.items()
            if key not in ("RecId", "SubOrganizationId")  # exclude unwanted fields
        }
        full_tenant_data["TenantId"] = trial_tenant.TenantId
        full_tenant_data["Category"] ="Customer"
        new_tenant = STPTenant(**full_tenant_data)
        db.add(new_tenant)
        db.flush()
        db.refresh(new_tenant)

        # Step 3: Validate Email & Phone
        invalid_emails = validate_emails([("EmailId", tenant.EmailId)])
        if invalid_emails:
            raise HTTPException(status_code=400, detail=f"Invalid email: {', '.join(invalid_emails)}")

        invalid_phones = validate_phones([("PrimaryContactNumber", tenant.PrimaryContactNumber)])
        if invalid_phones:
            raise HTTPException(status_code=400, detail=f"Invalid phone number: {', '.join(invalid_phones)}")

        # Step 4: Create Super Admin User
        UserFullName = f"{tenant.ContactFirstName or ''} {tenant.ContactMiddleName or ''} {tenant.ContactLastName or ''}".strip()
        user_data = {
            "UserId": tenant.EmailId,
            "TenantId": new_tenant.TenantId,
            "UserName": UserFullName,
            "Email": tenant.EmailId,
            "UserStatus": "Created",
            "TourStatus": "Active",
            "IsSuperAdmin": True,
            "SaasRole": "Customer Admin",
            "ProductId" : tenant.ProductId
        }
        user_schema = SignUpUsers(**user_data)
        user_result = register_new_user(db, user_schema, datetime.utcnow(), user_ip)
   
      
            # Background email task

        create_environment_and_mappings(
            db=db,
            tenant_id=new_tenant.TenantId,
            product_id=tenant.ProductId,
            current_user_id=tenant.EmailId
        )

        db.commit()
        response.status_code = 201 


        return {
            "message": "Trial and Tenant created successfully",
            "Email": tenant.EmailId,
            "TenantId": new_tenant.TenantId,
            "user": user_result
        }
    

    except IntegrityError as ex:
        db.rollback()
        error_msg = str(ex.orig)
        print(f"IntegrityError: {error_msg}")

        if 'unique_tenant_emailid' in error_msg:
            raise HTTPException(status_code=409, detail="Email already registered.")
        if 'unique_tenant_primarycontactnumber' in error_msg:
            raise HTTPException(status_code=409, detail="Contact Number already registered.")
        raise HTTPException(status_code=400, detail="Integrity constraint error.")
    except Exception as ex:
        db.rollback()
        print(f"Exception: {str(ex)}")
        exception_errors(ex)