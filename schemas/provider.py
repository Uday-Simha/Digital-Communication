from typing import Optional
from pydantic import BaseModel
from datetime import datetime
from common.enums import ProviderConnectionSettingstype

class ProvidersBase(BaseModel):
    ProviderId :str
    Name: Optional[str] = None
    ChannelId : Optional[str] = None
    Icon: Optional[bytes] = None
    IsActive: Optional[bool] = True

class ProvidersCreate(ProvidersBase):
    pass

class ProvidersUpdate(ProvidersBase):
    pass  # all fields optional for partial update

class ProvidersResponse(ProvidersBase):
    RecId: int

    # class Config:
    #     orm_mode  = True
    model_config = {"from_attributes": True}




class ProviderConnectionSettingsBase(BaseModel):
    ProviderId: Optional[str] = None
    Key: Optional[str] = None
    Label: Optional[str] = None
    IsRequired : Optional[bool] = False
    ProviderConnectionSettingsType: ProviderConnectionSettingstype
    IsEncrypted: Optional[bool] = False
    HelpText: Optional[str] = None
    DisplayOrder: Optional[int] = None
    WebHookSupport: Optional[bool] = False
    IsActive: Optional[bool] = True
    RecId : Optional[int] = None

class ProviderConnectionSettingsCreate(ProviderConnectionSettingsBase):
    pass


class ProviderConnectionSettingsUpdate(ProviderConnectionSettingsBase):
    pass


class ProviderConnectionSettingsOut(ProviderConnectionSettingsBase):
    pass

    # class Config:
    #     orm_mode  = True
    model_config = {"from_attributes": True}
