from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, func
from datetime import datetime

from app.db.session import get_db
from app.models.usage_request import UsageRequest 
from app.models.user import User
from app.api.deps import get_current_user, require_role
from app.schemas.request import RequestCreate, RequestResponse, PaginatedRequestResponse

router = APIRouter()

@router.get("", response_model=PaginatedRequestResponse) 
async def get_requests(
    page: int = Query(1, ge=1),
    per_page: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = select(UsageRequest)
    
    if current_user.role != "head":
        query = query.where(UsageRequest.user_id == current_user.id)

    total_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(total_query)
    total = total_result.scalar_one()

    query = query.order_by(UsageRequest.start_datetime.desc()).offset((page - 1) * per_page).limit(per_page)
    
    result = await db.execute(query)
    items = result.scalars().all()

    return {
        "items": items,
        "total": total,
        "page": page,
        "per_page": per_page
    }


@router.post("", response_model=RequestResponse) 
async def create_request(
    data: RequestCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if data.start_datetime >= data.end_datetime:
        raise HTTPException(status_code=422, detail="Окончание должно быть позже начала")

    new_req = UsageRequest(
        equipment_id=data.equipment_id,
        user_id=current_user.id,
        start_datetime=data.start_datetime,
        end_datetime=data.end_datetime,
        purpose=data.purpose,
        status="pending"
    )
    db.add(new_req)
    await db.commit()
    await db.refresh(new_req)
    return new_req

@router.patch("/{id}/approve")
async def approve_request(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("head"))
):
    """Одобрение заявки с проверкой пересечений (Ф-14)"""
    result = await db.execute(select(UsageRequest).where(UsageRequest.id == id))
    req = result.scalar_one_or_none()
    if not req:
        raise HTTPException(status_code=404, detail="Заявка не найдена")

    conflict_query = select(UsageRequest).where(
        and_(
            UsageRequest.equipment_id == req.equipment_id,
            UsageRequest.status == "approved",
            UsageRequest.id != req.id,
            UsageRequest.start_datetime < req.end_datetime,
            UsageRequest.end_datetime > req.start_datetime
        )
    )
    conflict = await db.execute(conflict_query)
    if conflict.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="Пересечение по времени с другой заявкой")

    req.status = "approved"
    req.decided_by = current_user.id
    req.decided_at = datetime.now()
    await db.commit()
    return req
