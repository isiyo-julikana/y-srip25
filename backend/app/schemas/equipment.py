from pydantic import BaseModel, Field
from datetime import date
from typing import Optional

class EquipmentBase(BaseModel):
    name: str = Field(
        ..., 
        min_length=2, 
        description="Наименование прибора",
        examples=["Микроскоп бинокулярный"]
    )
    model: Optional[str] = Field(
        None, 
        description="Модель или серийный номер",
        examples=["MBS-10"]
    )
    laboratory_id: int = Field(
        ..., 
        description="ID лаборатории",
        examples=[1]
    )
    commissioning_date: date = Field(
        ..., 
        description="Дата ввода в эксплуатацию (ГГГГ-ММ-ДД)",
        examples=["2024-01-15"]
    )
    status: str = Field(
        default="in_use", 
        description="Текущий статус: in_use (в работе), under_repair (в ремонте), written_off (списано)",
        examples=["in_use"]
    )
    note: Optional[str] = Field(
        None, 
        description="Дополнительные примечания"
    )

class EquipmentCreate(EquipmentBase):
    inventory_number: str = Field(
        ..., 
        min_length=3, 
        description="Уникальный инвентарный номер оборудования",
        examples=["INV-001", "INV-2025-99"]
    )

class EquipmentUpdate(BaseModel):
    # Инвентарный номер не включаем, так как по ТЗ его нельзя менять
    name: Optional[str] = Field(
        None, 
        min_length=2, 
        description="Новое наименование прибора"
    )
    model: Optional[str] = Field(
        None, 
        description="Новая модель или серийный номер"
    )
    laboratory_id: Optional[int] = Field(
        None, 
        description="Новый ID лаборатории"
    )
    commissioning_date: Optional[date] = Field(
        None, 
        description="Новая дата ввода в эксплуатацию"
    )
    status: Optional[str] = Field(
        None, 
        description="Новый статус (in_use, under_repair, written_off)"
    )
    note: Optional[str] = Field(
        None, 
        description="Новые примечания"
    )

class EquipmentResponse(EquipmentBase):
    id: int = Field(..., description="Уникальный ID оборудования", examples=[1])
    inventory_number: str = Field(..., description="Инвентарный номер", examples=["INV-001"])

    class Config:
        from_attributes = True
