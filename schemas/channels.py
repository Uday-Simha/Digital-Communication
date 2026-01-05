from typing import Optional
from pydantic import BaseModel
from datetime import datetime

class ChannelsBase(BaseModel):
    ChannelId : str
    ChannelName: Optional[str] = None
    Icon: Optional[bytes] = None
    IsActive: Optional[bool] = True

class ChannelsCreate(ChannelsBase):
    pass

class ChannelsUpdate(ChannelsBase):
    pass  # all fields optional for partial update

class ChannelsResponse(ChannelsBase):
    RecId: int

    # class Config:
    #     orm_mode  = True
    model_config = {"from_attributes": True}
