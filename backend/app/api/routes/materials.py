from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import Optional
from datetime import date

from app.db.session import get_db
from app.models.material import Material, MaterialTransaction
from app.models.user import User
from app.api.deps import get_current_user, require_role
from app.schemas.material import MaterialCreate, MaterialUpdate, MaterialResponse, MaterialTransactionCreate

router = APIRouter()

MAT_ERRORS = {
    401: {"description": "Требуется аутентификация"},
    403: {"description": "Недостаточно прав"},
    404: {"description": "Материал не найден"},
    422: {"description": "Ошибка валидации или недостаточно материала на складе"},
}

@router.get(
    "", 
    summary="Получить список материалов",
    description="Возвращает постраничный список материалов с текущими остатками.",
    responses={200: {"description": "Список получен"}, 401: MAT_ERRORS[401]}
)
async def get_materials(
    page: int = Query(1, ge=1),
    per_page: int = Query(10, ge=1, le=100),
    q: Optional[str] = Query(None, min_length=3, description="Поиск по наименованию"),
    low_stock_only: bool = Query(False, description="Показать только позиции ниже минимального остатка"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = select(Material)
    if q and len(q) >= 3:
        query = query.where(Material.name.ilike(f"%{q}%"))
    if low_stock_only:
        query = query.where(Material.current_stock < Material.min_stock)

    total_query = select(func.count()).select_from(query.subquery())
    total = (await db.execute(total_query)).scalar_one()

    query = query.order_by(Material.name).offset((page - 1) * per_page).limit(per_page)
    items = (await db.execute(query)).scalars().all()
    return {"items": items, "total": total, "page": page, "per_page": per_page}

@router.post(
    "", 
    response_model=MaterialResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создать новый материал",
    description="Добавляет новый материал в справочник. Доступно только для 'head'.",
    responses={201: {"description": "Материал создан"}, 401: MAT_ERRORS[401], 403: MAT_ERRORS[403], 422: MAT_ERRORS[422]}
)
async def create_material(
    data: MaterialCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("head"))
):
    new_mat = Material(**data.model_dump(), current_stock=0)
    db.add(new_mat)
    await db.commit()
    await db.refresh(new_mat)
    return new_mat

@router.post(
    "/{id}/transactions", 
    response_model=MaterialResponse,
    summary="Зарегистрировать движение материала",
    description="Регистрирует поступление (income) или расход (outcome) материала. Проверяет остаток при списании.",
    responses={
        200: {"description": "Движение успешно зарегистрировано"},
        401: MAT_ERRORS[401],
        404: MAT_ERRORS[404],
        422: {"description": "Недостаточно материала на складе или неверные данные"}
    }
)
async def create_transaction(
    id: int,
    data: MaterialTransactionCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    async with db.begin(): 
        result = await db.execute(select(Material).where(Material.id == id).with_for_update())
        mat = result.scalar_one_or_none()
        if not mat:
            raise HTTPException(status_code=404, detail="Материал не найден")

        if data.type == "outcome" and mat.current_stock < data.quantity:
            raise HTTPException(status_code=422, detail="Недостаточно материала на складе")

        if data.type == "income":
            mat.current_stock += data.quantity
        else:
            mat.current_stock -= data.quantity

        new_tx = MaterialTransaction(
            material_id=mat.id,
            type=data.type,
            quantity=data.quantity,
            date=data.date,
            laboratory_id=1,
            user_id=current_user.id,
            note=data.note
        )
        db.add(new_tx)
    
    await db.refresh(mat)
    return mat
