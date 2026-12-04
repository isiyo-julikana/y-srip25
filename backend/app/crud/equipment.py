from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_
from app import models
from app.schemas import EquipmentCreate, EquipmentUpdate
from typing import Optional

async def get_equipment(db: AsyncSession, equipment_id: int):
    """Получить одну единицу оборудования по ID."""
    result = await db.execute(select(models.Equipment).where(models.Equipment.id == equipment_id))
    return result.scalars().first()

async def get_equipment_by_inventory(db: AsyncSession, inventory_number: str):
    """Проверка уникальности инвентарного номера."""
    result = await db.execute(select(models.Equipment).where(models.Equipment.inventory_number == inventory_number))
    return result.scalars().first()

async def get_equipment_list(
    db: AsyncSession,
    skip: int = 0,
    limit: int = 10,
    q: Optional[str] = None,
    status: Optional[str] = None,
    laboratory_id: Optional[int] = None
):
    """Получить список с фильтрацией и пагинацией (Часть 2, п.2)."""
    query = select(models.Equipment)
    
    # Фильтрация
    if q and len(q) >= 3:
        query = query.where(or_(
            models.Equipment.name.ilike(f"%{q}%"),
            models.Equipment.inventory_number.ilike(f"%{q}%")
        ))
    if status:
        query = query.where(models.Equipment.status == status)
    if laboratory_id:
        query = query.where(models.Equipment.laboratory_id == laboratory_id)
        
    # Считаем общее количество до применения limit/offset
    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)
    
    # Сортировка и пагинация
    query = query.order_by(models.Equipment.inventory_number).offset(skip).limit(limit)
    result = await db.execute(query)
    
    return {"items": result.scalars().all(), "total": total}

async def create_equipment(db: AsyncSession, equipment_in: EquipmentCreate):
    """Создать новое оборудование."""
    db_equipment = models.Equipment(**equipment_in.model_dump())
    db.add(db_equipment)
    await db.commit()
    await db.refresh(db_equipment)
    return db_equipment

async def update_equipment(db: AsyncSession, db_equipment: models.Equipment, equipment_in: EquipmentUpdate):
    """Обновить оборудование (только переданные поля)."""
    update_data = equipment_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_equipment, field, value)
    await db.commit()
    await db.refresh(db_equipment)
    return db_equipment

async def delete_equipment(db: AsyncSession, db_equipment: models.Equipment):
    """Удалить оборудование (или списать, если по ТЗ это PATCH статуса)."""
    db_equipment.status = 'written_off'
    await db.commit()
    await db.refresh(db_equipment)
    return db_equipment
