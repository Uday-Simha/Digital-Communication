from typing import Optional,Any
from pydantic import BaseModel
from datetime import datetime

class MessageQueueCreate(BaseModel):
    ScheduledDateTime: Optional[datetime] = None
    Status: str
    TransactionType: str
    OrganizationId: int
    Payload: Optional[Any] = None
    Channel: Optional[str] = None
    DISMessageId: Optional[str] = None
    Provider: Optional[str] = None
    TransactionId: Optional[int] = None
    ContactId: Optional[int] = None
    IsActive: Optional[bool] = True
 
    # class Config:
    #     orm_mode  = True
    model_config = {"from_attributes": True}
 