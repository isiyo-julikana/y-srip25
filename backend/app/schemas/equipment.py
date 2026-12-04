from pydantic import BaseModel, Field
from datetime import date
from typing import Optional

class EquipmentBase(BaseModel):
    name: str = Field(..., min_length=2, description="Наименование оборудования")
    model: Optional[str] = None
    laboratory_id: int
    commissioning_date: date
    status: str = Field(default="in_use", pattern="^(in_use|under_repair|written_off)$")
    note: Optional[str] = None

class EquipmentCreate(EquipmentBase):
    inventory_number: str = Field(..., min_length=3, description="Уникальный инв. номер")

class EquipmentUpdate(BaseModel):
    name: Optional[str] = None
    model: Optional[str] = None
    laboratory_id: Optional[int] = None
    commissioning_date: Optional[date] = None
    status: Optional[str] = None
    note: Optional[str] = None

class EquipmentResponse(EquipmentBase):
    id: int
    inventory_number: str

    class Config:
        from_attributes = True
