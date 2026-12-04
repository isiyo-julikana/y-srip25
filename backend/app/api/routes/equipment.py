from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from pydantic import BaseModel
from typing import Optional
from datetime import date

from app.db.session import get_db
from app.models.equipment import Equipment
from app.models.user import User
from app.api.deps import get_current_user, require_role 
from app.schemas.equipment import EquipmentCreate, EquipmentUpdate, EquipmentResponse

router = APIRouter()

@router.get("")
async def get_equipment(
    page: int = Query(1, ge=1),
    per_page: int = Query(10, ge=1, le=100),
    q: Optional[str] = None,
    status: Optional[str] = None,
    laboratory_id: Optional[int] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user) 
):
    """
    Получение списка оборудования с фильтрацией и пагинацией.
    Фронтенд ожидает ответ в формате: { items: [], total: int, page: int, per_page: int }
    """
    query = select(Equipment)
    
    if q and len(q) >= 3:
        query = query.where(
            Equipment.name.ilike(f"%{q}%") | 
            Equipment.inventory_number.ilike(f"%{q}%")
        )
    if status:
        query = query.where(Equipment.status == status)
    if laboratory_id:
        query = query.where(Equipment.laboratory_id == laboratory_id)

    total_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(total_query)
    total = total_result.scalar_one()

    query = query.order_by(Equipment.inventory_number).offset((page - 1) * per_page).limit(per_page)
    
    result = await db.execute(query)
    items = result.scalars().all()

    return {
        "items": items,
        "total": total,
        "page": page,
        "per_page": per_page
    }

class EquipmentCreate(BaseModel):
    inventory_number: str
    name: str
    model: str | None = None
    laboratory_id: int
    commissioning_date: date
    status: str = "in_use"
    note: str | None = None

@router.post("", status_code=status.HTTP_201_CREATED)
async def create_equipment(
    data: EquipmentCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("head")) #
):
    existing = await db.execute(select(Equipment).where(Equipment.inventory_number == data.inventory_number))
    if existing.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, 
            detail="Инвентарный номер уже существует"
        )
    
    new_eq = Equipment(**data.model_dump())
    db.add(new_eq)
    await db.commit()
    await db.refresh(new_eq)
    return new_eq

@router.get("/{id}", response_model=EquipmentResponse)
async def get_equipment_by_id(
    id: int, 
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Получение карточки одной единицы оборудования"""
    result = await db.execute(select(Equipment).where(Equipment.id == id))
    eq = result.scalar_one_or_none()
    if not eq:
        raise HTTPException(status_code=404, detail="Оборудование не найдено")
    return eq

@router.put("/{id}", response_model=EquipmentResponse)
async def update_equipment(
    id: int,
    data: EquipmentUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("head")) 
):
    """Обновление данных оборудования (без изменения инв. номера)"""
    result = await db.execute(select(Equipment).where(Equipment.id == id))
    eq = result.scalar_one_or_none()
    if not eq:
        raise HTTPException(status_code=404, detail="Оборудование не найдено")
    
    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(eq, key, value)
    
    await db.commit()
    await db.refresh(eq)
    return eq

@router.patch("/{id}/status", response_model=EquipmentResponse)
async def update_equipment_status(
    id: int,
    status: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("head"))
):
    """Списание оборудования (изменение статуса)"""
    result = await db.execute(select(Equipment).where(Equipment.id == id))
    eq = result.scalar_one_or_none()
    if not eq:
        raise HTTPException(status_code=404, detail="Оборудование не найдено")
    
    eq.status = status
    await db.commit()
    await db.refresh(eq)
    return eq
