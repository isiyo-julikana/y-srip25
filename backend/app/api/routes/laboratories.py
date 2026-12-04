from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.db.session import get_db
from app.models.laboratory import Laboratory
from app.models.user import User
from app.api.deps import get_current_user

router = APIRouter()

@router.get("")
async def get_laboratories(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Получение списка всех лабораторий.
    Возвращает массив объектов (id, name, location).
    """
    result = await db.execute(select(Laboratory).order_by(Laboratory.name))
    laboratories = result.scalars().all()
    return laboratories
