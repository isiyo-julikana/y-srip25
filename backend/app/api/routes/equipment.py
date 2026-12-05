from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import Optional
from datetime import date

from app.db.session import get_db
from app.models.equipment import Equipment
from app.models.user import User
from app.api.deps import get_current_user, require_role 
from app.schemas.equipment import EquipmentCreate, EquipmentUpdate, EquipmentResponse

router = APIRouter()

COMMON_ERRORS = {
    401: {"description": "Требуется аутентификация (токен отсутствует или неверен)"},
    403: {"description": "Недостаточно прав (требуется роль head)"},
    404: {"description": "Оборудование не найдено"},
    422: {"description": "Ошибка валидации входных данных"},
}

@router.get(
    "", 
    summary="Получить список оборудования",
    description="Возвращает постраничный список оборудования с возможностью поиска, фильтрации и сортировки.",
    response_description="Объект с массивом элементов и общим количеством записей",
    responses={200: {"description": "Список успешно получен"}, 401: COMMON_ERRORS[401]}
)
async def get_equipment(
    page: int = Query(1, ge=1, description="Номер страницы"),
    per_page: int = Query(10, ge=1, le=100, description="Записей на странице"),
    q: Optional[str] = Query(None, min_length=3, description="Поиск по названию или инв. номеру (от 3 символов)"),
    status: Optional[str] = Query(None, description="Фильтр по статусу (in_use, under_repair, written_off)"),
    laboratory_id: Optional[int] = Query(None, description="Фильтр по ID лаборатории"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = select(Equipment)
    if q and len(q) >= 3:
        query = query.where(Equipment.name.ilike(f"%{q}%") | Equipment.inventory_number.ilike(f"%{q}%"))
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

    return {"items": items, "total": total, "page": page, "per_page": per_page}

@router.post(
    "", 
    response_model=EquipmentResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создать новое оборудование",
    description="Создает новую единицу оборудования. Доступно только для роли 'head'.",
    responses={
        201: {"description": "Оборудование успешно создано"},
        401: COMMON_ERRORS[401],
        403: COMMON_ERRORS[403],
        409: {"description": "Конфликт: инвентарный номер уже существует"},
        422: COMMON_ERRORS[422]
    }
)
async def create_equipment(
    data: EquipmentCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("head"))
):
    existing = await db.execute(select(Equipment).where(Equipment.inventory_number == data.inventory_number))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Инвентарный номер уже существует")
    
    new_eq = Equipment(**data.model_dump())
    db.add(new_eq)
    await db.commit()
    await db.refresh(new_eq)
    return new_eq

@router.get(
    "/{id}", 
    response_model=EquipmentResponse,
    summary="Получить карточку оборудования",
    description="Возвращает полную информацию об одной единице оборудования по её ID.",
    responses={200: {"description": "Данные получены"}, 401: COMMON_ERRORS[401], 404: COMMON_ERRORS[404]}
)
async def get_equipment_by_id(
    id: int, 
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(select(Equipment).where(Equipment.id == id))
    eq = result.scalar_one_or_none()
    if not eq:
        raise HTTPException(status_code=404, detail="Оборудование не найдено")
    return eq

@router.put(
    "/{id}", 
    response_model=EquipmentResponse,
    summary="Обновить данные оборудования",
    description="Обновляет данные оборудования. Инвентарный номер изменить нельзя. Доступно только для 'head'.",
    responses={
        200: {"description": "Данные обновлены"},
        401: COMMON_ERRORS[401],
        403: COMMON_ERRORS[403],
        404: COMMON_ERRORS[404],
        422: COMMON_ERRORS[422]
    }
)
async def update_equipment(
    id: int,
    data: EquipmentUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("head"))
):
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

@router.patch(
    "/{id}/status", 
    response_model=EquipmentResponse,
    summary="Списать оборудование",
    description="Переводит оборудование в статус 'written_off' (списано). Доступно только для 'head'.",
    responses={
        200: {"description": "Статус успешно изменен"},
        401: COMMON_ERRORS[401],
        403: COMMON_ERRORS[403],
        404: COMMON_ERRORS[404],
        422: COMMON_ERRORS[422]
    }
)
async def update_equipment_status(
    id: int,
    status: str = Query(..., description="Новый статус (обычно written_off)"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("head"))
):
    result = await db.execute(select(Equipment).where(Equipment.id == id))
    eq = result.scalar_one_or_none()
    if not eq:
        raise HTTPException(status_code=404, detail="Оборудование не найдено")
    
    eq.status = status
    await db.commit()
    await db.refresh(eq)
    return eq
