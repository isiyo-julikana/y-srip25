from pydantic import BaseModel, Field
from decimal import Decimal
from typing import Optional

class MaterialCreate(BaseModel):
    name: str = Field(..., min_length=2)
    unit: str = Field(..., max_length=16)
    min_stock: Decimal = Field(default=0, ge=0)

class MaterialUpdate(BaseModel):
    name: Optional[str] = None
    unit: Optional[str] = None
    min_stock: Optional[Decimal] = None

class MaterialResponse(BaseModel):
    id: int
    name: str
    unit: str
    min_stock: Decimal
    current_stock: Decimal

    class Config:
        from_attributes = True

class MaterialTransactionCreate(BaseModel):
    type: str = Field(..., pattern="^(income|outcome)$")
    quantity: Decimal = Field(..., gt=0, description="Количество должно быть больше 0")
    date: str 
    note: Optional[str] = None
