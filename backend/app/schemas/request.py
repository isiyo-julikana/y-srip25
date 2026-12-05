from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List

class RequestCreate(BaseModel):
    equipment_id: int = Field(
        ..., 
        description="ID оборудования, на которое подается заявка",
        examples=[1]
    )
    start_datetime: datetime = Field(
        ..., 
        description="Дата и время начала использования (ISO 8601)",
        examples=["2025-06-01T10:00:00"]
    )
    end_datetime: datetime = Field(
        ..., 
        description="Дата и время окончания использования (ISO 8601). Должно быть позже начала.",
        examples=["2025-06-01T12:00:00"]
    )
    purpose: Optional[str] = Field(
        None, 
        description="Цель использования оборудования",
        examples=["Проведение практикума по микробиологии"]
    )

# Вложенные схемы для ответа (чтобы на фронтенде были имена, а не просто ID)
class EquipmentNested(BaseModel):
    id: int = Field(..., description="ID оборудования", examples=[1])
    name: str = Field(..., description="Название оборудования", examples=["Микроскоп"])
    inventory_number: str = Field(..., description="Инвентарный номер", examples=["INV-001"])
    
    class Config: 
        from_attributes = True

class UserNested(BaseModel):
    id: int = Field(..., description="ID заявителя", examples=[2])
    full_name: str = Field(..., description="ФИО заявителя", examples=["Иванов Иван Иванович"])
    
    class Config: 
        from_attributes = True

class RequestResponse(BaseModel):
    id: int = Field(..., description="ID заявки", examples=[10])
    start_datetime: datetime = Field(..., description="Начало использования", examples=["2025-06-01T10:00:00"])
    end_datetime: datetime = Field(..., description="Окончание использования", examples=["2025-06-01T12:00:00"])
    status: str = Field(..., description="Статус заявки (pending, approved, rejected, completed)", examples=["pending"])
    purpose: Optional[str] = Field(None, description="Цель использования", examples=["Практикум"])
    equipment: EquipmentNested = Field(..., description="Объект оборудования, на которое подана заявка")
    user: UserNested = Field(..., description="Объект пользователя, подавшего заявку")

    class Config:
        from_attributes = True

class PaginatedRequestResponse(BaseModel):
    items: List[RequestResponse] = Field(..., description="Список заявок на текущей странице")
    total: int = Field(..., description="Общее количество заявок", examples=[42])
    page: int = Field(..., description="Текущая страница", examples=[1])
    per_page: int = Field(..., description="Количество записей на странице", examples=[10])
