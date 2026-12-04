from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import Optional
from datetime import date
from decimal import Decimal

from app.db.session import get_db
from app.models.material import Material, MaterialTransaction
from app.models.user import User
from app.api.deps import get_current_user, require_role 
from app.schemas.material import MaterialCreate, MaterialUpdate, MaterialResponse, MaterialTransactionCreate

router = APIRouter()
@router.get("")
async def get_materials(
    page: int = Query(1, ge=1),
    per_page: int = Query(10, ge=1, le=100),
    q: Optional[str] = None,
    low_stock_only: bool = False,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = select(Material)
    
    if q and len(q) >= 3:
        query = query.where(Material.name.ilike(f"%{q}%"))
    if low_stock_only:
        query = query.where(Material.current_stock < Material.min_stock)

    total_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(total_query)
    total = total_result.scalar_one()

    query = query.order_by(Material.name).offset((page - 1) * per_page).limit(per_page)
    
    result = await db.execute(query)
    items = result.scalars().all()

    return {
        "items": items,
        "total": total,
        "page": page,
        "per_page": per_page
    }

@router.post("", response_model=MaterialResponse)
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

@router.post("/{id}/transactions", response_model=MaterialResponse)
async def create_transaction(
    id: int,
    data: MaterialTransactionCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user) 
):
    """
    Регистрация поступления или расхода.
    """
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
            date=date.today(),
            laboratory_id=1, 
            user_id=current_user.id,
            note=data.note
        )
        db.add(new_tx)
    
    await db.refresh(mat)
    return mat
