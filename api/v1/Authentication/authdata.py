import base64
import binascii
from datetime import datetime, timezone
import json
import logging
import os
from pydantic import BaseModel
from sqlalchemy.orm import Session
import re
from fastapi import HTTPException,Request
from models.transaction_models import   STPOrganization, STPOrganizationProfile, STPOrganizationSettings, STPUserSettings, STPUsersList
import uuid
import bcrypt
from fastapi import HTTPException
from common.enums import UserStatus,LoginType,TokenPurpose
from datetime import datetime, timedelta
from sqlalchemy.future import select
from sqlalchemy.orm import Session
from common.dates import make_naive
from sqlalchemy.exc import SQLAlchemyError






def create_organization(
    db: Session,
    TenantId: int,
    TenantName: str,
    TenantType: str,
    Industries: str,
    AddressLine: str,
    PrimaryContactNumber: str,
    State: str,
    EmailId: str,
    Website: str,
    ContactFirstName: str,
    ContactMiddleName: str,
    ContactLastName: str,
    CountryCode: str,
    TenantTypeSize: str,
    IsActive: bool,
    UserFullName: str,
    PrimaryContactDesignation: str,
):
    try:
        # Create a new organization instance directly
        new_organization = STPOrganization(
            OrganizationId=TenantId,
            OrganizationName=TenantName,
            OrganizationType=TenantType,
            Industries=Industries,
            AddressLine1=AddressLine,
            AddressLine2=None,               
            City=None,                       
            RegistrationNumber=None,         
            ZipCode=None,                               
            CompanyRegistrationNo=None,      
            PrimaryContactName=None,        
            PrimaryContactNumber=PrimaryContactNumber,
            PrimaryContactDesignation=PrimaryContactDesignation,
            State=State,
            Website=Website,
            ContactFirstName=ContactFirstName,
            ContactMiddleName=ContactMiddleName,
            ContactLastName=ContactLastName,
            Country=CountryCode,
            OrganizationSize=TenantTypeSize,
            IsActive=IsActive,
            ContactName=UserFullName,
            PrimaryContact=UserFullName,
            BillingContactEmailId=EmailId,
            BillingContactNumber=PrimaryContactNumber,
            PrimaryContactEmailId=EmailId,
            BillingFirstName=ContactFirstName,
            BillingMiddleName=ContactMiddleName,
            BillingLastName=ContactLastName,
            BillingContactDesignation=PrimaryContactDesignation,
        )

        db.add(new_organization)
        db.flush()
        db.refresh(new_organization)

        return new_organization

    except Exception as ex:
        print("Error creating organization:", ex)
        return None


def create_User(
    db: Session,
    TenantId: int,
    PasswordHash: str,
    EmailId: str,
    FullName: str,
    IsActive: bool,
):
    try:
        # Create a new user instance directly
        new_user = STPUsersList(
            OrganizationId=int(TenantId),
            UserId=EmailId,
            UserName=FullName,
            PasswordHash=PasswordHash,
            Email=EmailId,
            IsActive=IsActive,
            UserRole="Admin",
            UserStatus="Created",
            TourStatus="Active",
            CreatedBy=EmailId,
            ModifiedBy=EmailId
        )

        db.add(new_user)
        db.flush()
        db.refresh(new_user)  # get generated ID back

        return new_user

    except Exception as ex:
        print(f"Error creating user: {ex}")
        raise


def create_orgsettings(
    db: Session,
    TenantId: int,
    UserId: str,
    IsActive: bool,
    DefaultDateFormat: str,
    DefaultTimezoneId: str,
):
    try:
        # Create a new org settings instance directly
        new_orgsettings = STPOrganizationSettings(
            OrganizationId=int(TenantId),
            DefaultLanguageId="LUG-01",  
            AllowDomains=None,           
            ThemeDirection=False,        
            DefaultTimeZone=DefaultTimezoneId,
            DefaultDateFormat=DefaultDateFormat,
            CreatedBy=UserId,
            ModifiedBy=UserId,
            IsActive=IsActive,
        )

        db.add(new_orgsettings)
        db.flush()   # ensures PKs are available

        return new_orgsettings

    except Exception as ex:
        print(f"Error creating new_orgsettings: {ex}")
        return None

def create_org_profile(
    db: Session,
    TenantId: int,
    UserId: str,
    IsActive: bool,
    Logo: bytes | None = None,
    DarkLogo: bytes | None = None,
    Favicon: bytes | None = None,
    ImageType: str | None = None,
):
    try:
        # Create a new org profile instance directly
        new_orgbrandings = STPOrganizationProfile(
            OrganizationId=int(TenantId),
            CreatedBy=UserId,
            ModifiedBy=UserId,
            IsActive=IsActive,
            Logo=Logo,
            DarkLogo=DarkLogo,
            Favicon=Favicon,
            ImageType=ImageType,
        )

        db.add(new_orgbrandings)
        db.flush()  # ensures RecId / OrganizationProfileId is available

        return new_orgbrandings

    except Exception as ex:
        print(f"Error creating org profile: {ex}")
        return None



def create_usersettings(
    db: Session,
    TenantId: int,
    UserId: str,
    DefaultDateFormat: str,
    DefaultTimezoneId: str,
    IsActive: bool,
    DefaultTimeZoneValue:str,
):
    try:
        new_usersettings = STPUserSettings(
            OrganizationId=int(TenantId),
            DefaultLanguageId="LUG-01",           
            ThemeDirection=False,
            DefaultTimeZoneValue=DefaultTimeZoneValue, 
            DefaultTimeZone=DefaultTimezoneId,
            DefaultDateFormat=DefaultDateFormat,
            CreatedBy=UserId,
            ModifiedBy=UserId,
            UserId= UserId,
            IsActive=IsActive,
        )

        print("New user settings instance created:", new_usersettings)

        db.add(new_usersettings)
        db.flush()
        db.refresh(new_usersettings)  # get RecId / PK populated

        return new_usersettings

    except Exception as ex:
        print(f"Error creating usersettings: {ex}")
        return None
