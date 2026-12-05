from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.schemas.user import UserLogin, Token, UserCreate, UserResponse
from app.models.user import User
from app.core.security import verify_password, create_access_token, get_password_hash
from app.db.session import get_db
from app.api.deps import require_role

router = APIRouter()

# Словарь общих ошибок для документации
AUTH_ERRORS = {
    401: {"description": "Неверный логин или пароль (Unauthorized)"},
    422: {"description": "Ошибка валидации переданных данных"},
}

@router.post(
    "/login", 
    response_model=Token,
    summary="Вход в систему",
    description="Аутентификация пользователя по логину и паролю. При успехе возвращает JWT-токен.",
    response_description="JWT-токен, роль и ФИО пользователя",
    responses={
        200: {"description": "Успешный вход"},
        **AUTH_ERRORS
    }
)
async def login(user_data: UserLogin, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.username == user_data.username))
    user = result.scalar_one_or_none()
    
    if not user or not verify_password(user_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный логин или пароль"
        )
    
    access_token = create_access_token(data={"sub": str(user.id), "role": user.role})
    return {
        "access_token": access_token, 
        "token_type": "bearer",
        "role": user.role,
        "full_name": user.full_name
    }

@router.post(
    "/register", 
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Регистрация нового пользователя",
    description="Создает нового пользователя. Доступно только для роли 'head'.",
    response_description="Данные созданного пользователя",
    responses={
        201: {"description": "Пользователь успешно создан"},
        401: {"description": "Требуется аутентификация"},
        403: {"description": "Недостаточно прав (требуется роль head)"},
        409: {"description": "Пользователь с таким логином уже существует"},
        422: AUTH_ERRORS[422]
    }
)
async def register(
    user_data: UserCreate, 
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("head")) 
):
    existing = await db.execute(select(User).where(User.username == user_data.username))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="Пользователь с таким логином уже существует")

    new_user = User(
        username=user_data.username,
        password_hash=get_password_hash(user_data.password),
        full_name=user_data.full_name,
        role=user_data.role
    )
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    return new_user
