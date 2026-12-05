from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, extract
from datetime import date
from typing import Optional

from app.db.session import get_db
from app.models.user import User
from app.models.equipment import Equipment
from app.models.material import Material, MaterialTransaction
from app.models.usage_request import UsageRequest
from app.api.deps import get_current_user

router = APIRouter()

@router.get(
    "/summary",
    summary="Получить сводную аналитику",
    description="Возвращает агрегированные показатели (метрики) и данные для диаграмм за указанный период. Агрегация выполняется на стороне БД.",
    responses={
        200: {"description": "Данные аналитики успешно получены"},
        401: {"description": "Требуется аутентификация"},
        422: {"description": "Ошибка валидации дат"}
    }
)
async def get_analytics(
    date_from: date = Query(..., description="Дата начала периода (ГГГГ-ММ-ДД)"),
    date_to: date = Query(..., description="Дата окончания периода (ГГГГ-ММ-ДД)"),
    laboratory_id: Optional[int] = Query(None, description="Фильтр по ID лаборатории"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    eq_count = await db.scalar(select(func.count(Equipment.id)))
    
    mat_total_query = (
        select(func.sum(MaterialTransaction.quantity))
        .where(MaterialTransaction.type == 'outcome')
        .where(MaterialTransaction.date >= date_from)
        .where(MaterialTransaction.date <= date_to)
    )
    if laboratory_id:
        mat_total_query = mat_total_query.where(MaterialTransaction.laboratory_id == laboratory_id)
    mat_total = await db.scalar(mat_total_query) or 0

    load_hours = await db.scalar(
        select(func.sum(extract('epoch', UsageRequest.end_datetime - UsageRequest.start_datetime) / 3600))
        .where(UsageRequest.status == 'approved')
        .where(UsageRequest.start_datetime >= date_from)
        .where(UsageRequest.start_datetime <= date_to)
    ) or 0

    mat_query = (
        select(Material.name, func.sum(MaterialTransaction.quantity).label('total'))
        .join(MaterialTransaction, Material.id == MaterialTransaction.material_id)
        .where(MaterialTransaction.type == 'outcome')
        .where(MaterialTransaction.date >= date_from)
        .where(MaterialTransaction.date <= date_to)
        .group_by(Material.name)
        .order_by(func.sum(MaterialTransaction.quantity).desc())
    )
    if laboratory_id:
        mat_query = mat_query.where(MaterialTransaction.laboratory_id == laboratory_id)
    
    mat_chart_data = [{"name": row[0], "value": float(row[1])} for row in (await db.execute(mat_query)).all()]

    eq_query = (
        select(Equipment.name, func.count(UsageRequest.id).label('req_count'))
        .join(UsageRequest, Equipment.id == UsageRequest.equipment_id)
        .where(UsageRequest.status == 'approved')
        .where(UsageRequest.start_datetime >= date_from)
        .where(UsageRequest.start_datetime <= date_to)
        .group_by(Equipment.name)
    )
    if laboratory_id:
        eq_query = eq_query.where(Equipment.laboratory_id == laboratory_id)

    eq_chart_data = [{"name": row[0], "value": row[1]} for row in (await db.execute(eq_query)).all()]

    return {
        "metrics": {
            "total_equipment": eq_count,
            "total_materials_used": float(mat_total),
            "total_load_hours": round(float(load_hours), 1)
        },
        "charts": {
            "materials": mat_chart_data,
            "equipment_load": eq_chart_data
        }
    }
