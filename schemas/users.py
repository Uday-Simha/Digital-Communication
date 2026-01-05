from typing import List, Optional
from pydantic import BaseModel, EmailStr, Field

from common.enums import DefaultDateFormat,Userrole,UserStatus,TourStatus

class UserSettings(BaseModel):
    UserId: str
    DefaultTimeZoneValue: str
    DefaultLanguageId: str
    DefaultDateFormat: DefaultDateFormat   # Assuming your enum `defaultdateformat` maps to string
    ThemeDirection: Optional[bool] = True
    IsActive: Optional[bool] = True
    OrganizationId: int
    RecId: int
    DefaultTimeZone: str

class CreateUserSettings(UserSettings):
    pass

class UpdateUserSettings(UserSettings):
    pass


class profilepic(BaseModel):
    UserId : str
    Username : str 
    ProfilePicture : str 


class Createprofilepic(profilepic):
    pass

class Updateprofilepic(profilepic):
    pass

class Patchprofilepic(BaseModel):
    Username : Optional[str] | None | None = None
    ProfilePicture : bytes | None | None = None



class UsersList(BaseModel):
    UserId: Optional[str] = None
    UserName: str
    PasswordHash: Optional[str] = None
    Email: EmailStr
    IsSuperAdmin: Optional[bool] = False
    IsActive: Optional[bool] = True
    RecId: Optional[int] = None

class CreateUsersList(UsersList):
    pass

class UpdateUsersList(UsersList):
    pass


class GetAllCards(profilepic):
    RecId: int = Field(..., description="RecId cannot be null")
    
    # class Config:
    #     orm_mode = True
    model_config = {"from_attributes": True}