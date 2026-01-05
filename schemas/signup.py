from datetime import datetime
from decimal import Decimal
import os
from typing import ClassVar, Optional,Text
from pydantic import BaseModel, Field,ConfigDict
from sqlalchemy import text
from common.enums import Organizationtype, SaasRoles,industries,Organizationsize,LoginType,UserStatus,TourStatus, Category, Userrole,TenantType,TenantTypeSizes
from fastapi_jwt_auth_md import AuthJWT
from dotenv import load_dotenv


 
load_dotenv(override=True)
 

class Tenant(BaseModel):
    OrganizationName: Optional[str] = None
    Category: Category
    OrganizationType:Organizationtype
    Industries :Optional[industries] = None # type: ignore
    AddressLine : Optional[str] = None
    CountryCode :str
    State  : Optional[str] = None 
    EmailId  : Optional[str] = None 
    Website  : Optional[str] = None
    ContactFirstName  :str
    ContactMiddleName  :  Optional[str] = None
    ContactLastName  : Optional[str]
    PrimaryContactNumber : str
    PrimaryContactDesignation :Optional[str]
    OrganizationTypeSize : Optional[Organizationsize] = None # type: ignore
    DefaultCurrency : str | None=None




class TrialTenants(BaseModel):
    TenantName: Optional[str] = None
    TenantType: TenantType
    # PaidBy: PaidBy
    Industries: Optional[industries] = None
    # Category: Optional[Categorys] = None
    AddressLine: Optional[str] = None
    CountryCode: str
    State: Optional[str] = None
    EmailId: Optional[str] = None
    Website: Optional[str] = None
    ContactFirstName: str
    ContactMiddleName: Optional[str] = None
    ContactLastName: Optional[str] = None
    PrimaryContactNumber: str
    PrimaryContactDesignation: Optional[str] = None
    TenantTypeSize: Optional[TenantTypeSizes] = None
    DefaultCurrency: Optional[str] = None
    Domain: Optional[str] = None
    # TenantStatus: TenantStatus
    # PartnerId: Optional[str] = None
    IsActive : Optional[bool] = None
    OtherIndustry : Optional[Text] = None
    CurrencyList : Optional[Text] = None
    ProductId : Optional[str] = None
    # Customer: Optional[int] = None
    LocationId: Optional[str] = None
    ApiId: Optional[int] = None
    UiId: Optional[int] = None
    DataBaseId: Optional[str] = None




class Login(BaseModel):
    Email : str
    PasswordHash : str
    





class SignUpUsers(BaseModel):
    UserId: Optional[str] = None
    ProductId: Optional[str] = None
    TenantId: Optional[int] = None
    UserName: str
    Email: str
    UserStatus: UserStatus
    TourStatus: TourStatus
    IsSuperAdmin: bool
    PartnerId: Optional[str] = None
    SaasRole: SaasRoles
    IsActive : Optional[bool] = None
    EmailsForRecieptForwarding : Optional[Text] = None

    
class Userlog(BaseModel):
    LogId:Optional[str]
    UserId :str
    LoginDateTime:datetime
    IPAddress :str
    LoginType :LoginType
    TokenExpiryDateTime:datetime
    Email :str
    EnableAndDisable :bool
    CreatedBy : str
    ModifiedBy : str
    TenantId : int
    TokenPurpose :str
    JWTToken: str




class Settings(BaseModel):
    authjwt_secret_key: str = os.getenv('ENCRYPTION_KEY')


@AuthJWT.load_config
def get_config():
    return Settings()



#     class Config:
#         orm_mode = True
# @AuthJWT.load_config
# def get_config():
#     return Settings()