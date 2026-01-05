from pydantic import BaseModel
from typing import Optional



class TemplatesBase(BaseModel):
    TemplateName: Optional[str] = None
    ChannelRecId: Optional[int] = None
    Subject: Optional[str] = None
    Content: Optional[str] = None
    IsActive: Optional[bool] = True


class TemplatesCreate(TemplatesBase):
    """Fields required when creating a template"""
    pass

class TemplatesUpdate(TemplatesBase):
    """Fields allowed for update"""
    pass


class TemplatesInDB(TemplatesBase):
    RecId: int

    # class Config:
    #     orm_mode = True  # allows ORM mapping
    model_config = {"from_attributes": True}
