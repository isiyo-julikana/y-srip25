from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional

from app import crud, schemas
from app.database import get_db # Функция получения сессии БД (создадим на шаге 4)

router = APIRouter(prefix="/api/equipment", tags=["Оборудование"])

@router.get("/", response_model=schemas.PaginatedResponse)
async def read_equipment_list(
    page: int = Query(1, ge=1, description="Номер страницы"),
    per_page: int = Query(10, ge=1, le=100, description="Записей на страницу"),
    q: Optional[str] = Query(None, min_length=3, description="Поиск по названию или инв. номеру"),
    status: Optional[str] = Query(None),
    laboratory_id: Optional[int] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """Получить список оборудования с фильтрацией и пагинацией."""
    skip = (page - 1) * per_page
    result = await crud.equipment.get_equipment_list(db, skip, per_page, q, status, laboratory_id)
    
    
    return {
        "items": result["items"],
        "total": result["total"],
        "page": page,
        "per_page": per_page
    }

@router.post("/", response_model=schemas.EquipmentResponse, status_code=201)
async def create_new_equipment(
    equipment_in: schemas.EquipmentCreate,
    db: AsyncSession = Depends(get_db)
):
    """Создать оборудование. Проверяем уникальность инв. номера."""
    existing = await crud.equipment.get_equipment_by_inventory(db, equipment_in.inventory_number)
    if existing:
        raise HTTPException(status_code=409, detail="Инвентарный номер уже существует")
    
    return await crud.equipment.create_equipment(db, equipment_in)

@router.get("/{equipment_id}", response_model=schemas.EquipmentResponse)
async def read_equipment(
    equipment_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Получить карточку оборудования по ID."""
    db_equipment = await crud.equipment.get_equipment(db, equipment_id)
    if not db_equipment:
        raise HTTPException(status_code=404, detail="Оборудование не найдено")
    return db_equipment

@router.put("/{equipment_id}", response_model=schemas.EquipmentResponse)
async def update_equipment_info(
    equipment_id: int,
    equipment_in: schemas.EquipmentUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Обновить данные оборудования."""
    db_equipment = await crud.equipment.get_equipment(db, equipment_id)
    if not db_equipment:
        raise HTTPException(status_code=404, detail="Оборудование не найдено")
    return await crud.equipment.update_equipment(db, db_equipment, equipment_in)

@router.delete("/{equipment_id}", response_model=schemas.EquipmentResponse)
async def delete_equipment_item(
    equipment_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Списать оборудование (перевод в статус written_off)."""
    db_equipment = await crud.equipment.get_equipment(db, equipment_id)
    if not db_equipment:
        raise HTTPException(status_code=404, detail="Оборудование не найдено")
    return await crud.equipment.delete_equipment(db, db_equipment)
