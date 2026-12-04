from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class RequestCreate(BaseModel):
    equipment_id: int
    start_datetime: datetime
    end_datetime: datetime
    purpose: Optional[str] = None

class EquipmentNested(BaseModel):
    id: int
    name: str
    inventory_number: str
    class Config: from_attributes = True

class UserNested(BaseModel):
    id: int
    full_name: str
    class Config: from_attributes = True

class RequestResponse(BaseModel):
    id: int
    start_datetime: datetime
    end_datetime: datetime
    status: str
    purpose: Optional[str]
    equipment: EquipmentNested
    user: UserNested          

    class Config:
        from_attributes = True

class PaginatedRequestResponse(BaseModel):
    items: list[RequestResponse]
    total: int
    page: int
    per_page: int
