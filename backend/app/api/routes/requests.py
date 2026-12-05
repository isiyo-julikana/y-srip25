from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_
from datetime import datetime

from app.db.session import get_db
from app.models.usage_request import UsageRequest
from app.models.user import User
from app.api.deps import get_current_user, require_role
from app.schemas.request import RequestCreate, RequestResponse, PaginatedRequestResponse

router = APIRouter()

REQ_ERRORS = {
    401: {"description": "Требуется аутентификация"},
    403: {"description": "Недостаточно прав (требуется роль head)"},
    404: {"description": "Заявка не найдена"},
    422: {"description": "Неверные даты или данные запроса"},
    409: {"description": "Конфликт: пересечение по времени с другой заявкой"},
}

@router.get(
    "", 
    response_model=PaginatedRequestResponse,
    summary="Получить список заявок",
    description="Возвращает список заявок. Лаборант видит только свои, заведующий (head) — все.",
    responses={200: {"description": "Список получен"}, 401: REQ_ERRORS[401]}
)
async def get_requests(
    page: int = Query(1, ge=1),
    per_page: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = select(UsageRequest)
    if current_user.role != "head":
        query = query.where(UsageRequest.user_id == current_user.id)

    total = (await db.execute(select(func.count()).select_from(query.subquery()))).scalar_one()
    query = query.order_by(UsageRequest.start_datetime.desc()).offset((page - 1) * per_page).limit(per_page)
    items = (await db.execute(query)).scalars().all()

    return {"items": items, "total": total, "page": page, "per_page": per_page}

@router.post(
    "", 
    response_model=RequestResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создать заявку на оборудование",
    description="Создает новую заявку со статусом 'pending'. Время окончания должно быть позже времени начала.",
    responses={201: {"description": "Заявка создана"}, 401: REQ_ERRORS[401], 422: REQ_ERRORS[422]}
)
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

@router.patch(
    "/{id}/approve", 
    response_model=RequestResponse,
    summary="Одобрить заявку",
    description="Меняет статус заявки на 'approved'. Проверяет пересечение по времени с другими одобренными заявками на это же оборудование. Только для 'head'.",
    responses={
        200: {"description": "Заявка одобрена"},
        401: REQ_ERRORS[401],
        403: REQ_ERRORS[403],
        404: REQ_ERRORS[404],
        409: REQ_ERRORS[409]
    }
)
async def approve_request(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("head"))
):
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
    if (await db.execute(conflict_query)).scalar_one_or_none():
        raise HTTPException(status_code=409, detail="Пересечение по времени с другой заявкой")

    req.status = "approved"
    req.decided_by = current_user.id
    req.decided_at = datetime.now()
    await db.commit()
    await db.refresh(req)
    return req
