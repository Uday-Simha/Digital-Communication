import base64
import codecs
import hashlib
import json
import secrets
from typing import Dict, List, Optional, Type
import uuid
import bcrypt
from fastapi_jwt_auth_md.exceptions import MissingTokenError
import httpx
from jwt.exceptions import ExpiredSignatureError ,InvalidTokenError,DecodeError,InvalidSignatureError
from fastapi import Depends, HTTPException, Request, Security, requests,status
from sqlalchemy import text
from api.v1.Authentication.authdata import create_User, create_org_profile, create_organization, create_orgsettings, create_usersettings
from models.transaction_models import STPOrganization, STPOrganizationProfile, STPOrganizationSettings, STPUserProfilePics, STPUserSettings, STPUsersList
from common.enums import TenantStatus, UserStatus,LoginType,TokenPurpose
from common.exception.errors import exception_errors
from database.db_psql import AsyncSession
from models.saasdb_models import STPApiConfiguration, STPCountries, STPDataBaseTable, STPEnvironmentConfig, STPOrganizationEnvironmentConfig, STPProduct, STPTenantProductMapping, STPUIConfiguration, STPUsers,STPActivityLogs,STPTenant
from datetime import datetime, timedelta, timezone
from fastapi_jwt_auth_md import AuthJWT
from passlib.context import CryptContext
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import padding
from cryptography.hazmat.backends import default_backend
from sqlalchemy.future import select
from sqlalchemy.orm import aliased, Session
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
import logging
from urllib.parse import quote_plus
from cryptography.hazmat.primitives import hashes, hmac
# Configure logging
from dotenv import load_dotenv
import requests
import os
import binascii

from sqlalchemy import Tuple, create_engine, or_
from sqlalchemy.orm import sessionmaker, Session

from schemas.signup import Login


logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

load_dotenv(override=True)
# Read values from the .env file
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")  # Keep it as a string
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")  # URL encode the password
DB_Name = os.getenv("DB_Name", "")  # URL encode the DB name
print("GoGermany ",DB_HOST,DB_PORT,DB_USER,DB_PASSWORD,DB_Name)


def create_session_maker(db_details):
    NEW_POSTGRES_URL = f"postgresql+asyncpg://{db_details.UserName}:{quote_plus(db_details.Password)}@{db_details.DatabaseServer}:{db_details.Port}/{db_details.DatabaseName}"
    # NEW_POSTGRES_URL = f"postgresql+asyncpg://{db_details.UserName}:{db_details.Password}@{db_details.DatabaseServer}:{db_details.Port}/{db_details.DatabaseName}"
    return NEW_POSTGRES_URL

def get_async_session_local(url: str) -> sessionmaker:
    """Create and return a sessionmaker for the given database URL."""
    engine = create_async_engine(url, echo=False)
    return sessionmaker(
        bind=engine,
        class_=AsyncSession,
        autocommit=False,
        autoflush=False
    )

async def get_all_items2(orgId, db: AsyncSession):
    try:
        # Query to get organization connection details
        result = await db.execute(
            select(STPOrganizationEnvironmentConfig, STPTenant)
            .join(STPTenant, STPOrganizationEnvironmentConfig.OrganizationId == STPTenant.TenantId)
            .filter(STPOrganizationEnvironmentConfig.OrganizationId == orgId,
                    STPOrganizationEnvironmentConfig.ProductId == os.getenv("ProductId"))
        )
        environments = result.all()

        if not environments:
            raise Exception(f"No environment config found for Organization ID {orgId}")
        
        # Step 2: Decryption setup
        key = load_encryption_key1()
        fields_to_decrypt = {
            "DatabaseServer", "DatabaseName", 
            "UserName", "Password", "DatabaseType"
        }

        db_details = []
        session_local = None

        for env, tenent in environments:
            # Fetch corresponding database info
            db_result = await db.execute(
                select(STPDataBaseTable).filter(
                    STPDataBaseTable.DataBaseId == env.DataBaseId
                )
            )
            db_info = db_result.scalars().first()
            if not db_info:
                continue

            # Convert to dict
            db_info_dict = db_info.__dict__.copy()

            # Step 3: Decrypt sensitive fields
            for field in fields_to_decrypt:
                encrypted_val = db_info_dict.get(field)
                if encrypted_val:
                    try:
                        encrypted_bytes = base64.b64decode(encrypted_val)
                        decrypted_val = decrypt_token(encrypted_bytes, key)
                        db_info_dict[field] = decrypted_val
                    except Exception:
                        # Log or silently skip
                        pass             

            url = create_session_maker_schema(db_info_dict)

            db_details.append({
                'db_details': db_info_dict,
                'url': url,
                'DefaultCurrency': tenent.DefaultCurrency,
                'OrganizationId': env.OrganizationId
            })

            # Set session factory with the first valid URL
            if session_local is None:
                session_local = get_async_session_local(url)

        if session_local is None:
            raise HTTPException(status_code=404, detail=f"No valid DB session created for Organization {orgId}")

        return session_local

    except Exception as ex:
        raise HTTPException(status_code=500, detail=f"An error occurred: {str(ex)}")
    finally:
        db.close()




def register_new_user(db, users, current_datetime, user_ip,notification:str = None):
    existing_user = db.query(STPUsers).filter(STPUsers.Email == users.Email).first()
    print("38 existing_user",existing_user)
    if existing_user:
            raise HTTPException(status_code=409, detail="The Email Id is already in use. Please use Another Email id for Registering to Digi Xpense.")


    else:
        return handle_new_user(db, users, current_datetime, user_ip,notification)




def handle_new_user(db, users, current_datetime, user_ip,notification):
    hashed_password = bcrypt.hashpw(b"auto_generated_password", bcrypt.gensalt())

    new_user = STPUsers(
        UserId = users.Email,
        TenantId=users.TenantId,
        UserName=users.UserName,  # Ensure this field exists in the `users` object
        Email=users.Email,  
        UserStatus=UserStatus.Created,
        TourStatus=users.TourStatus,
        IsSuperAdmin=users.IsSuperAdmin,
        PartnerId = users.PartnerId,
        ProductId = users.ProductId,
        SaasRole=users.SaasRole if users.SaasRole else None,  # Set to None if not provided
        PasswordHash=hashed_password.decode('utf-8'),
    )
    print("117 new_user",new_user)
    db.add(new_user)
    db.flush()
    db.refresh(new_user)
    new_user_id = new_user.UserId
    print("117 new_user",new_user_id)
    verification_param = str(uuid.uuid4())
    valid_upto = current_datetime + timedelta(hours=24)
    tenant_id = users.TenantId
    print( "users.ProductId", users.ProductId)

    product = db.query(STPProduct).filter(STPProduct.ProductId == users.ProductId).first()
    print("product",product)

    new_log_entry = STPActivityLogs(
        UserId=new_user_id,
        LoginDateTime=current_datetime,
        JWTToken=verification_param,
        IPAddress=user_ip,
        LoginType=LoginType.System,
        TokenExpiryDateTime=valid_upto,
        TenantId=tenant_id,
        Email=users.Email,
        PartnerId = users.PartnerId,
        CreatedBy = new_user_id,
        ModifiedBy = new_user_id,
        TokenPurpose=TokenPurpose.Registration
    )

    db.add(new_log_entry)
    db.flush()

    

    print("weekend")
    # Step 5: Send Email & Log
    if notification:
        # Send verification with frontend link
        send_registration_email_signup(users.Email, verification_param, send_email_flag="True")
    else:
        if product and product.ReDirectUrl:
            send_registration_email_signup(users.Email, verification_param, redirect_url=product.ReDirectUrl)
        else:
            send_registration_email_signup(users.Email, verification_param)


    return {"message": "User created successfully", "UserStatus": UserStatus.Created ,"PasswordHash": new_user.PasswordHash}

# new_user.PasswordHash


def send_registration_email_signup(email, registration_token, send_email_flag: str = None, redirect_url: str = None):
    frontend_url = os.getenv("FRONTEND_URL")

    if send_email_flag:
        # Reset password flow using frontend URL
        confirmation_link = f"{frontend_url}/auth/resetform?Email={email}&token={registration_token}&transaction={send_email_flag}"
        html_content = f"""
        <html>
            <body>
                <p>Click the link to reset your password:</p>
                <p><a href="{confirmation_link}">Reset Password</a></p>
            </body>
        </html>
        """

    elif redirect_url:
        # Only use redirect URL (do not use frontend URL here)
        confirmation_link = f"{redirect_url}?Email={email}&token={registration_token}"
        html_content = f"""
        <html>
            <body>
                <p>Click below to complete your registration:</p>
                <p><a href="{confirmation_link}">Complete Registration</a></p>
            </body>
        </html>
        """

    else:
        # Fallback to Email Verification using frontend URL
        confirmation_link = f"{frontend_url}/resetform?Email={email}&token={registration_token}"
        html_content = f"""
        <html>
            <body>
                <p>Click the link to verify your email:</p>
                <p><a href="{confirmation_link}">Verify Email</a></p>
            </body>
        </html>
        """

    # Email payload
    payload = {
        "sender": {"name": "Balaji Eepa", "email": "campaign@stayconnect.io"},
        "to": [{"email": email}],
        "subject": "Confirm Registration",
        "htmlContent": html_content
    }

    send_email(payload)
    return confirmation_link  # Optional for logging or debugging




##########################################################################################################################################################

 


def send_email(payload: dict):
    api_key = os.getenv("BREVO_API_KEY")  # Securely fetch the API key from environment variables

    headers = {
        "accept": "application/json",
        "api-key": api_key,
        "content-type": "application/json"
    }

    # Send the POST request to the external URL
    response = requests.post("https://api.brevo.com/v3/smtp/email", json=payload, headers=headers)

    # Parse the response content to extract the message ID
    message_info: dict = json.loads(response.content.decode("utf-8"))
    message_id = message_info.get("messageId", None)
    print(message_id)
    print("jittt")
    # Check if the email was sent successfully
    if response.status_code != 201:
        raise HTTPException(status_code=response.status_code, detail=response.text)

    return message_id

async def async_send_email(payload: dict):
    print("aziaam")
    api_key = os.getenv("BREVO_API_KEY")
    if not api_key:
        print("❌ BREVO_API_KEY not found in environment variables.")
        return

    headers = {
        "accept": "application/json",
        "api-key": api_key,
        "content-type": "application/json"
    }

    try:
        async with httpx.AsyncClient() as client:
            response = await client.post("https://api.brevo.com/v3/smtp/email", json=payload, headers=headers)
        
        print("🔁 Response status code:", response.status_code)
        print("🔁 Response text:", response.text)

        if response.status_code != 201:
            raise HTTPException(status_code=response.status_code, detail=response.text)

        try:
            message_info = response.json()
        except Exception as e:
            print("❌ Failed to parse response JSON.")
            print(response.text)
            raise HTTPException(status_code=500, detail=f"Invalid response format: {e}")

        message_id = message_info.get("messageId", None)
        print("📩 Email message ID:", message_id)
        return message_id

    except Exception as e:
        print(f"❌ Error occurred in async_send_email: {e}")




def reset_password(db: Session, token: str, email: str, new_password: str, current_datetime: datetime):  # type: ignore
    # Query the user log to verify the token and email
    user_log = db.query(STPActivityLogs).filter(
        STPActivityLogs.JWTToken == token,
        STPActivityLogs.Email == email,
        STPActivityLogs.TokenExpiryDateTime >= current_datetime
    ).first()

    if user_log:
        print("rams")
        # User and token are valid, proceed to update the user's password and status
        user = db.query(STPUsers).filter(STPUsers.UserId == user_log.UserId).first()
        new_tenant = db.query(STPTenant).filter(STPTenant.TenantId == user_log.TenantId).first()
        
        if user and new_tenant:
            # Hash the new password
            hashed_password = bcrypt.hashpw(new_password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
            user.PasswordHash = hashed_password
            user.UserStatus = UserStatus.PasswordReset

            # Commit changes to the central database
            db.commit()
            print("koroko")

            # Get the session maker for the transactional database
            transactional_db_details = get_all_items1(new_tenant.TenantId, db)
            if not transactional_db_details:
                raise HTTPException(status_code=404, detail="Invalid database connection details")

            # Handle the update in the transactional database
            with transactional_db_details() as transactional_session:
                # Find the user in the transactional database
                print("nkfbekfb")
                transactional_user = transactional_session.query(STPUsersList).filter(
                    STPUsersList.Email == email
                ).first()

                if transactional_user:
                    # Update the status and password in the transactional database
                    transactional_user.UserStatus = UserStatus.PasswordReset
                    # transactional_user.PasswordHash = hashed_password
  
                    # Commit the changes in the transactional database
                    transactional_session.commit()
                else:
                    raise HTTPException(status_code=404, detail="User not found in the transactional database")

            error_massage = {"message": "Password reset successfully", "Status": UserStatus.PasswordReset}
            raise HTTPException(status_code=280, detail=error_massage)

        else:
            raise HTTPException(status_code=404, detail="User or tenant not found")
    else:
        raise HTTPException(status_code=404, detail="Invalid verification token or expired")

    




def load_encryption_key():
    encoded_key = os.getenv("ENCRYPTION_KEY")
    if not encoded_key:
        raise ValueError("ENCRYPTION_KEY environment variable is not set")

    try:
        # First try base64
        key = base64.b64decode(encoded_key)
        if len(key) not in [16, 24, 32]:  # AES valid key lengths
            raise ValueError("Base64-decoded key length is invalid")
        return key
    except (binascii.Error, ValueError):
        try:
            # Then try hex
            key = bytes.fromhex(encoded_key)
            if len(key) not in [16, 24, 32]:
                raise ValueError("Hex-decoded key length is invalid")
            return key
        except ValueError:
            raise ValueError("ENCRYPTION_KEY is neither valid base64 nor hex")
        
key = load_encryption_key()


def derive_iv(token: str, key: bytes) -> bytes:
    h = hmac.HMAC(key, hashes.SHA256(), backend=default_backend())
    h.update(token.encode())
    return h.finalize()[:16]  
 
def encrypt_token(token: str, key: bytes) -> bytes:
    iv = derive_iv(token, key)  # Initialization vector
    padder = padding.PKCS7(128).padder()
    padded_data = padder.update(token.encode()) + padder.finalize()
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    encryptor = cipher.encryptor()
    encrypted_token = iv + encryptor.update(padded_data) + encryptor.finalize()
    return encrypted_token
 
 
def decrypt_token(encrypted_token: bytes, key: bytes) -> str:
    iv = encrypted_token[:16]
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    decryptor = cipher.decryptor()
    decrypted_padded_token = decryptor.update(encrypted_token[16:]) + decryptor.finalize()
    unpadder = padding.PKCS7(128).unpadder()
    token = unpadder.update(decrypted_padded_token) + unpadder.finalize()
    return token.decode()
 
 ###
def hash_token(encrypted_token: bytes) -> str:
    return hashlib.sha256(encrypted_token).hexdigest()
 
def decode_base64_key(base64_key):
    return base64.b64decode(base64_key)


def hash_api_key(api_key: str) -> str:
    return hashlib.sha256(api_key.encode()).hexdigest()

def generate_api_key() -> str:
    return f"xkeydigi-{secrets.token_urlsafe(32)}{secrets.token_urlsafe(32)}-{secrets.token_urlsafe(16)}"

def handle_new_user_api_key(db, users, current_datetime, user_ip):

    api_key = generate_api_key()
    hashed_key = hash_api_key(api_key)
    end_date = datetime(2154, 12, 31, tzinfo=timezone.utc).replace(tzinfo=None)

    hashed_password = bcrypt.hashpw(b"auto_generated_password", bcrypt.gensalt())
    new_user = STPUsers(
        UserId = users.Email,
        TenantId=users.TenantId,
        UserName=users.UserName,  # Ensure this field exists in the `users` object
        Email=users.Email,  
        UserStatus=UserStatus.Created,
        TourStatus=users.TourStatus,
        IsSuperAdmin=users.IsSuperAdmin,
        PartnerId = users.PartnerId,
        ProductId = users.ProductId,
        SaasRole=users.SaasRole if users.SaasRole else None,  # Set to None if not provided
        PasswordHash=hashed_password.decode('utf-8'),
    )
    print("117 new_user",new_user)
    db.add(new_user)
    db.flush()
    db.refresh(new_user)
    new_user_id = new_user.UserId
    print("117 new_user",new_user_id)
    valid_upto = current_datetime + timedelta(hours=24)
    tenant_id = users.TenantId

    new_log_entry = STPActivityLogs(
        UserId=new_user_id,
        LoginDateTime=current_datetime,
        JWTToken=hashed_key,
        IPAddress=user_ip,
        LoginType=LoginType.System,
        TokenExpiryDateTime=valid_upto,
        TenantId=tenant_id,
        Email=users.Email,
        PartnerId = users.PartnerId,
        CreatedBy = new_user_id,
        ModifiedBy = new_user_id,
        TokenPurpose=TokenPurpose.Registration
    )

    db.add(new_log_entry)
    db.flush()

    return {
        "message": "User created successfully",
        "UserStatus": UserStatus.Created,
        "ApiKey": api_key
    }


#############################################################


def verify_password(plain_password: str, hashed: str) -> bool:
    """Verify a password against its hash"""
    return bcrypt.checkpw(
        plain_password.encode("utf-8"),
        hashed.encode("utf-8"),
    )


async def login(db: AsyncSession, login: Login, request: Request, Authorize: AuthJWT = Depends()):
    try:
        async with db as session:
            # Fetch user from the main database
            result = await session.execute(
                select(STPUsers).filter(
                    STPUsers.Email == login.Email,
                    STPUsers.IsActive == True,
                    STPUsers.ProductId ==os.getenv("ProductId")
                )
            )
            user = result.scalars().first()
            if user is None:
                raise HTTPException(status_code=404, detail="User not found")

            # Ensure tenant allows transaction login
            result = await session.execute(
                select(STPTenantProductMapping).where(
                    STPTenantProductMapping.TenantId == user.TenantId,
                    STPTenantProductMapping.AllowTransactionLogin.is_(True)
                )
            )
            product_mapping = result.scalars().first()
            if not product_mapping:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Transaction login is not allowed for this tenant."
                )

            # Verify password
            valid_password = verify_password(login.PasswordHash, user.PasswordHash)
            if not valid_password:
                raise HTTPException(status_code=401, detail="Invalid email or password")

            # If password reset status, update to Registered
            if user.UserStatus == UserStatus.PasswordReset:
                user.UserStatus = UserStatus.Registered
                session.add(user)
                await session.commit()

            # Get transactional DB session
            transactional_db_details = await get_all_items2(user.TenantId, db)
            if not transactional_db_details:
                raise HTTPException(status_code=404, detail="Invalid database connection details")

            async with transactional_db_details() as transactional_session:
                result = await transactional_session.execute(
                    select(STPUsersList).filter(
                        STPUsersList.Email == login.Email,
                        STPUsersList.IsActive == True
                    )
                )
                transactional_user = result.scalars().first()
                if not transactional_user:
                    raise HTTPException(status_code=401, detail="User is not active in the transactional database")

            # Fetch roles + settings from transactional DB
            async with transactional_db_details() as transactional_session:
                user_roles_query = await transactional_session.execute(
                    select(
                        STPUsersList.UserId,STPUsersList.UserRole,
                        STPUserSettings.DefaultDateFormat, STPUserSettings.DefaultTimeZone,
                        STPUserSettings.DefaultLanguageId, STPUserSettings.ThemeDirection,
                        STPUserSettings.DefaultTimeZoneValue,STPUserProfilePics.ProfilePicture,
                        STPOrganizationProfile.Logo, STPOrganizationProfile.DarkLogo,
                        STPOrganizationProfile.Favicon, STPOrganizationSettings.AllowDomains,
                        STPOrganizationSettings.DefaultLanguageId.label('OrgDefaultLanguageId')
                    )
                    .outerjoin(STPOrganizationSettings, STPOrganizationSettings.OrganizationId == STPUsersList.OrganizationId)
                    .outerjoin(STPUserSettings, STPUsersList.UserId == STPUserSettings.UserId)
                    .outerjoin(STPUserProfilePics, STPUserProfilePics.UserId == STPUsersList.UserId)
                    .outerjoin(STPOrganizationProfile, STPOrganizationProfile.OrganizationId == STPUsersList.OrganizationId)
                    .filter(STPUsersList.UserId == transactional_user.UserId)
                )
                user_roles = user_roles_query.all()

            # Process user/org settings
            user_settings_columns = [
                "DefaultDateFormat", "DefaultTimeZone", "DefaultLanguageId",
                "ThemeDirection", "DefaultTimeZoneValue","ProfilePicture",
                "Logo", "DarkLogo", "Favicon",
            ]
            org_settings_columns = ["AllowDomains", "OrgDefaultLanguageId"]

            user_settings_set, org_settings_set = set(), set()


            for row in user_roles:
                if isinstance(row, tuple):
                    row = row[0]

                # Decode images if present
                profilepic = codecs.decode(row.ProfilePicture) if row.ProfilePicture else None
                logo_64 = codecs.decode(row.Logo) if row.Logo else None
                darklog_64 = codecs.decode(row.DarkLogo) if row.DarkLogo else None
                favicon_64 = codecs.decode(row.Favicon) if row.Favicon else None

                user_settings_set.add(
                    tuple((
                        row.DefaultDateFormat, row.DefaultTimeZone,
                        row.DefaultLanguageId, row.ThemeDirection,
                        row.DefaultTimeZoneValue,profilepic,
                        logo_64, darklog_64, favicon_64
                    ))
                )
                org_settings_set.add(tuple((row.AllowDomains, row.OrgDefaultLanguageId)))


            user_settings = [dict(zip(user_settings_columns, setting)) for setting in user_settings_set]
            org_settings = [dict(zip(org_settings_columns, setting)) for setting in org_settings_set]

            # Claims (NO UserPermissions now)
            user_claims = {
                "OrganizationId": transactional_user.OrganizationId,
                "Email": transactional_user.Email,
                "UserId": transactional_user.UserId,
                "UserName": transactional_user.UserName,
                "UserSettings": [{key: value for key, value in setting.items() if key not in ["ProfilePicture", "Logo", "DarkLogo", "Favicon"]}
                                        for setting in user_settings], 
                "OrgSettings": org_settings,
                "UserRole": transactional_user.UserRole,
                "ProductId": user.ProductId
            }

            # Generate JWT tokens

            expires = timedelta(hours=10)
            token = Authorize.create_access_token(subject=user.UserId, algorithm="HS256", expires_time=expires, user_claims=user_claims)

            encrypted_token = encrypt_token(token, key)
            jwt_token_base64 = base64.b64encode(encrypted_token).decode('utf-8')

            ENCRYPTION_KEY = decode_base64_key(os.getenv("ENCRYPTION_KEY"))

            decrypted_token = decrypt_token(encrypted_token, ENCRYPTION_KEY)
            
            expires_time = timedelta(days=30)
            refresh_token = Authorize.create_refresh_token(
                subject=user.UserId, algorithm="HS256", expires_time=expires_time, user_claims=user_claims
            )
            encrypted_token1 = encrypt_token(refresh_token, key)
            rfr_token_base64 = base64.b64encode(encrypted_token1).decode('utf-8')
            current_datetime = datetime.now()
            user_ip = request.client.host
                

            # Log activity
            current_datetime = datetime.now()
            user_ip = request.client.host
            async with db as session:
                user_log = STPActivityLogs(
                    UserId=user.UserId,
                    LoginDateTime=current_datetime,
                    JWTToken=jwt_token_base64,
                    RefreshToken=rfr_token_base64,
                    IPAddress=user_ip,
                    LoginType=LoginType.User,
                    TokenExpiryDateTime=current_datetime + expires,
                    RefreshTokenExpiryDateTime=current_datetime + expires_time,
                    TenantId=user.TenantId,
                    TokenPurpose=TokenPurpose.Login,
                    Email=user.Email,
                    CreatedBy=user.UserId,
                    ModifiedBy=user.UserId
                )
                session.add(user_log)
                await session.commit()

            return {
                "access_token": token,
                "refresh_token": refresh_token,
                "Email": transactional_user.Email,
                "UserId": transactional_user.UserId,
                "UserName": transactional_user.UserName,
                "OrganizationId": transactional_user.OrganizationId,
                "UserSettings": user_settings,
                "OrganizationSettings": org_settings,
                "Status": UserStatus.Registered,
                "UserRole": transactional_user.UserRole
            }

    except Exception as ex:
        print("from login error:", str(ex))
        exception_errors(ex)



################




def get_sync_session_local(url: str) -> sessionmaker:
    """Create and return a sessionmaker for the given database URL."""
    engine = create_engine(url, echo=False)
    return sessionmaker(
        bind=engine,
        class_=Session,
        autocommit=False,
        autoflush=False
    )
def create_session_maker_schema(db_details):
    
    # NEW_POSTGRES_URL = f"postgresql+psycopg://{db_details.UserName}:{db_details.Password}@{db_details.DatabaseServer}:{db_details.Port}/{db_details.DatabaseName}"
    NEW_POSTGRES_URL = f"postgresql+psycopg://{db_details["UserName"]}:{quote_plus(db_details["Password"])}@{db_details["DatabaseServer"]}:{db_details["Port"]}/{db_details["DatabaseName"]}"
    return NEW_POSTGRES_URL

from sqlalchemy.future import select
from sqlalchemy.orm import sessionmaker

def get_all_items1(org_id: int, session: Session):
    try:
        # Get environment configs for the given org
        result = session.execute(
            select(STPOrganizationEnvironmentConfig, STPTenant)
            .join(STPTenant, STPOrganizationEnvironmentConfig.OrganizationId == STPTenant.TenantId)
            .filter(STPOrganizationEnvironmentConfig.OrganizationId == org_id)
        )
        environments = result.all()
        print(1420)
        print(1419, environments)
        if not environments:
            raise Exception(f"No environment config found for Organization ID {org_id}")
 
        # Step 2: Decryption setup
        key = load_encryption_key1()
        fields_to_decrypt = {
            "DatabaseServer", "DatabaseName",
            "UserName", "Password", "DatabaseType"
        }

        db_details = []
        session_local = None
 
        for env,tenent in environments:
            print(1435)
            # Fetch corresponding database info
            db_result = session.execute(
                select(STPDataBaseTable).filter(
                    STPDataBaseTable.DataBaseId == env.DataBaseId
                )
            )
            db_info = db_result.scalars().first()
            if not db_info:
                continue
 
            # Convert to dict
            db_info_dict = db_info.__dict__.copy()
 
            # Step 3: Decrypt sensitive fields
            for field in fields_to_decrypt:
                encrypted_val = db_info_dict.get(field)
                if encrypted_val:
                    try:
                        encrypted_bytes = base64.b64decode(encrypted_val)
                        decrypted_val = decrypt_token(encrypted_bytes, key)
                        db_info_dict[field] = decrypted_val
                    except Exception:
                        # Log or silently skip
                        pass             
            url = create_session_maker_schema(db_info_dict)
            db_details.append({
                'db_details': db_info_dict,
                'url': url,
                'DefaultCurrency': tenent.DefaultCurrency,
                'OrganizationId': env.OrganizationId
            })
            print(1467, db_details)
        if not db_details:
            raise Exception("No database details found")
 
        # Return the sessionmaker instance using the first DB
        return get_sync_session_local(db_details[0]['url'])
 
    finally:
        session.close()


# Correctly setup and pass session maker for schema functions
async def fetch_all_items_schema(model: Type, session_factory: sessionmaker, schema_name: str) -> List[Dict]:
    """Fetch all items from a specified model using the provided session factory."""
    async with session_factory() as session:
        print(schema_name)
        # Set the search path to the specified schema
        await session.execute(text(f'SET search_path TO {schema_name}'))
       
        stmt = select(model)
        result = await session.execute(stmt)
        rows = result.scalars().all()
        return rows

######################


def sign_up_set_password(
    db: Session,
    token: str,
    email: str,
    new_password: str,
    current_datetime: datetime,
    flag: bool
):
    # 1. Validate token and user log
    user_log = db.query(STPActivityLogs).filter(
        STPActivityLogs.JWTToken == token,
        STPActivityLogs.Email == email,
        STPActivityLogs.TokenExpiryDateTime >= current_datetime
    ).first()

    if not user_log:
        raise HTTPException(status_code=404, detail="Invalid verification token or expired")

    # 2. Fetch the user and tenant
    user = db.query(STPUsers).filter(STPUsers.UserId == user_log.UserId).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    new_tenant = db.query(STPTenant).filter(STPTenant.TenantId == user_log.TenantId).first()
    if not new_tenant:
        raise HTTPException(status_code=404, detail="Tenant not found")

    # 3. Fetch country info (optional but you had timezone setup)
    country = db.query(STPCountries).filter(
        STPCountries.CountryCode == new_tenant.CountryCode
    ).first()

    default_dateformat = country.DateFormat if country else "yyyy-MM-dd"
    default_timezoneid = country.DefaultTimezoneId if country else "UTC"
    DefaultTimeZoneValue = country.TimezoneValue

    # 4. Reset password
    hashed_password = bcrypt.hashpw(new_password.encode('utf-8'), bcrypt.gensalt())
    user.PasswordHash = hashed_password.decode('utf-8')
    user.UserStatus = UserStatus.PasswordReset
    db.commit()
    db.refresh(user)

    # 5. Tenant setup (only if flag is True)
    if flag:
        session_local = get_all_items1(new_tenant.TenantId, db)
        with session_local() as session:
            # check if org already exists
            existing_org = session.query(STPOrganization).filter(
                STPOrganization.OrganizationId == new_tenant.TenantId
            ).first()

            if not existing_org:

                # --- Create Organization ---
                new_org = create_organization(
                    session,
                    new_tenant.TenantId,
                    new_tenant.TenantName,
                    new_tenant.TenantType,
                    new_tenant.Industries,
                    new_tenant.AddressLine,
                    new_tenant.PrimaryContactNumber,
                    new_tenant.State,
                    new_tenant.EmailId,
                    new_tenant.Website,
                    new_tenant.ContactFirstName,
                    new_tenant.ContactMiddleName,
                    new_tenant.ContactLastName,
                    new_tenant.CountryCode,
                    new_tenant.TenantTypeSize,
                    new_tenant.IsActive,
                    user.UserName,
                    new_tenant.PrimaryContactDesignation
                )
                

                # --- Create User (Admin for org) ---
                new_user = create_User(
                    session,
                    new_tenant.TenantId,
                    user.PasswordHash,
                    new_tenant.EmailId,
                    user.UserName,
                    new_tenant.IsActive,
                )

                # --- Create Org Settings ---
                new_orgsettings = create_orgsettings(
                    session,
                    new_tenant.TenantId,
                    new_user.UserId,
                    new_tenant.IsActive,
                    default_dateformat,
                    default_timezoneid,
                )

                # --- Create Org Branding/Profile ---
                new_orgprofile = create_org_profile(
                    session,
                    new_tenant.TenantId,
                    new_user.UserId,
                    new_tenant.IsActive,
                )

                # --- Create User Settings ---
                create_usersettings(
                    session,
                    new_tenant.TenantId,
                    new_user.UserId,
                    default_dateformat,
                    default_timezoneid,
                    new_tenant.IsActive,
                    DefaultTimeZoneValue
                )

                session.commit()

            else:
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        
                print("Organization already exists, skipping setup.")

    return {"message": "Password reset successfully", "User Status": UserStatus.PasswordReset}



#################


# def authorize_endpoint(authorize: AuthJWT, include_usersettings: bool = False):
#     """Authorize an endpoint and fetch user/org info from JWT"""
#     authorize.jwt_required()
#     raw_jwt = authorize.get_raw_jwt()
#     user_id: str = authorize.get_jwt_subject()
#     org_id: int = raw_jwt.get("OrganizationId")

#     if include_usersettings:
#         usersettings = raw_jwt.get("UserSettings")
#         language = usersettings[0].get("DefaultLanguageId") if usersettings else None
#         return user_id, org_id, language

#     return user_id, org_id



def authorize_endpoint(
    request: Request,
    authorize: AuthJWT,
    include_usersettings: bool = False
):

    # ✅ API KEY FLOW
    if getattr(request.state, "api_key_auth", False):

        user_id = request.headers.get("userid")
        org_id_header = request.headers.get("organizationid")

        if not user_id or not org_id_header:
            raise HTTPException(
                status_code=400,
                detail="userid and organizationid headers are required"
            )

        try:
            org_id = int(org_id_header)
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail="organizationid must be an integer"
            )

        language = "en"
        return (user_id, org_id, language) if include_usersettings else (user_id, org_id)

    # ✅ JWT FLOW
    authorize.jwt_required()
    raw_jwt = authorize.get_raw_jwt()

    user_id: str = authorize.get_jwt_subject()
    org_id: int = raw_jwt.get("OrganizationId")

    if include_usersettings:
        usersettings = raw_jwt.get("UserSettings")
        language = usersettings[0].get("DefaultLanguageId") if usersettings else None
        return user_id, org_id, language

    return user_id, org_id


###############################################################################################################################


def create_environment_and_mappings(
    db: Session,
    tenant_id: int,
    product_id: int,
    current_user_id: str
):
    # Step 1: Get Product Config
    has_api = db.query(STPApiConfiguration).filter(STPApiConfiguration.ProductId == product_id).first()
    has_ui = db.query(STPUIConfiguration).filter(STPUIConfiguration.ProductId == product_id).first()
    has_db = db.query(STPDataBaseTable).filter(STPDataBaseTable.ProductId == product_id).first()
    product = db.query(STPProduct).filter(STPProduct.ProductId == product_id).first()
    productname = product.ProductName if product else "Unknown"

    new_org_env = None
    existing_org_env = db.query(STPOrganizationEnvironmentConfig).filter(
        STPOrganizationEnvironmentConfig.ProductId == product_id,
        STPOrganizationEnvironmentConfig.OrganizationId == tenant_id
    ).first()
    if not existing_org_env:
    # Step 2: Use actual config if any exists
        if has_api or has_ui or has_db:
            new_org_env = STPOrganizationEnvironmentConfig(
                ProductId=product_id,
                LocationId=has_api.LocationId if has_api else (has_ui.LocationId if has_ui else has_db.LocationId),
                ApiId=has_api.RecId if has_api else None,
                UiId=has_ui.RecId if has_ui else None,
                DataBaseId=has_db.DataBaseId if has_db else None,
                CreatedBy=current_user_id,
                ModifiedBy=current_user_id,
                OrganizationId=tenant_id
            )
            db.add(new_org_env)
            print("kookok",new_org_env.__dict__)
            db.commit()
            print(f"[INFO] Environment config created from actual product config for TenantId: {tenant_id}")

        else:
            # Step 3: Fallback to default environment config
            default_env = db.query(STPEnvironmentConfig).filter(
                STPEnvironmentConfig.ProductId == product_id,
                STPEnvironmentConfig.IsDefault == True
            ).first()

            if default_env:
                new_org_env = STPOrganizationEnvironmentConfig(
                    ProductId=product_id,
                    LocationId=default_env.LocationId,
                    ApiId=default_env.ApiId,
                    UiId=default_env.UiId,
                    DataBaseId=default_env.DatabaseId,
                    CreatedBy=current_user_id,
                    ModifiedBy=current_user_id,
                    OrganizationId=tenant_id
                )
                db.add(new_org_env)
                db.commit()
                print(f"[INFO] Environment config created from default_env for TenantId: {tenant_id}")
            else:
                print(f"[WARN] No config found in product tables or default_env for ProductId: {product_id}")

        # Step 4: Create Product Mappings
        if new_org_env:
            new_mapping = STPTenantProductMapping(
                ProductId=product_id,
                TenantId=tenant_id,
                AllowTransactionLogin=True,
                IsActive=True,
                CreatedBy=current_user_id,
                ModifiedBy=current_user_id,
                ProductName=productname,
                PaidBy="Customer"
            )
            db.add(new_mapping)

            db.commit()
            print(f"[INFO] Product mapping created for TenantId: {tenant_id}")




########################################################################################



def load_encryption_key1():
    encoded_key = os.getenv("ENCRYPTION_KEY_DATABASE")
    print("from 90encoded_key", encoded_key)
    if not encoded_key:
        raise ValueError("ENCRYPTION_KEY environment variable is not set")
 
    try:
        # First try base64
        key = base64.b64decode(encoded_key)
        if len(key) not in [16, 24, 32]:  # AES valid key lengths
            raise ValueError("Base64-decoded key length is invalid")
        return key
    except (binascii.Error, ValueError):
        try:
            # Then try hex
            key = bytes.fromhex(encoded_key)
            if len(key) not in [16, 24, 32]:
                raise ValueError("Hex-decoded key length is invalid")
            return key
        except ValueError:
            raise ValueError("ENCRYPTION_KEY is neither valid base64 nor hex")