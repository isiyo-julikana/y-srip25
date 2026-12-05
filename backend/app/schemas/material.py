from pydantic import BaseModel, Field
from decimal import Decimal
from typing import Optional
from datetime import date as DateType 

class MaterialCreate(BaseModel):
    name: str = Field(
        ..., 
        min_length=2, 
        description="Наименование материала",
        examples=["Спирт этиловый", "Перчатки нитриловые"]
    )
    unit: str = Field(
        ..., 
        max_length=16, 
        description="Единица измерения (шт, л, кг, мл)",
        examples=["л", "шт"]
    )
    min_stock: Decimal = Field(
        default=0, 
        ge=0, 
        description="Минимальный остаток для контроля (должен быть >= 0)",
        examples=[5, 10]
    )

class MaterialUpdate(BaseModel):
    name: Optional[str] = Field(
        None, 
        min_length=2, 
        description="Новое наименование (если требуется изменить)",
        examples=["Спирт медицинский"]
    )
    unit: Optional[str] = Field(
        None, 
        max_length=16, 
        description="Новая единица измерения",
        examples=["л"]
    )
    min_stock: Optional[Decimal] = Field(
        None, 
        ge=0, 
        description="Новый минимальный остаток",
        examples=[8]
    )

class MaterialResponse(BaseModel):
    id: int = Field(..., description="ID материала", examples=[1])
    name: str = Field(..., description="Наименование", examples=["Спирт"])
    unit: str = Field(..., description="Ед. изм.", examples=["л"])
    min_stock: Decimal = Field(..., description="Минимальный остаток", examples=[5])
    current_stock: Decimal = Field(..., description="Текущий остаток на складе", examples=[3])

    class Config:
        from_attributes = True

class MaterialTransactionCreate(BaseModel):
    type: str = Field(
        ..., 
        pattern="^(income|outcome)$", 
        description="Тип операции: income (поступление) или outcome (расход/списание)",
        examples=["outcome", "income"]
    )
    quantity: Decimal = Field(
        ..., 
        gt=0, 
        description="Количество (должно быть строго больше 0)",
        examples=[2.5, 10]
    )
    date: DateType = Field(
        ..., 
        description="Дата операции (ГГГГ-ММ-ДД)",
        examples=["2025-02-10"]
    )
    note: Optional[str] = Field(
        None, 
        description="Причина расхода или примечание",
        examples=["Использование в лабораторной работе №3"]
    )
