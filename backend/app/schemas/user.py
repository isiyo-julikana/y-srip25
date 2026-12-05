from pydantic import BaseModel, Field
from typing import Optional

class UserLogin(BaseModel):
    username: str = Field(
        ..., 
        description="Логин пользователя",
        examples=["head1", "lab1"]
    )
    password: str = Field(
        ..., 
        description="Пароль в открытом виде (будет проверен по хешу)",
        examples=["password123"]
    )

class UserCreate(BaseModel):
    username: str = Field(
        ..., 
        min_length=3, 
        description="Уникальный логин (минимум 3 символа)",
        examples=["lab2"]
    )
    password: str = Field(
        ..., 
        min_length=8, 
        description="Пароль (минимум 8 символов)",
        examples=["securepass123"]
    )
    full_name: str = Field(
        ..., 
        description="ФИО сотрудника",
        examples=["Сидорова Анна Алексеевна"]
    )
    role: str = Field(
        ..., 
        pattern="^(head|lab_assistant)$", 
        description="Роль пользователя: head (заведующий) или lab_assistant (лаборант)",
        examples=["lab_assistant"]
    )

class UserResponse(BaseModel):
    id: int = Field(..., description="Уникальный идентификатор пользователя", examples=[2])
    username: str = Field(..., description="Логин", examples=["lab1"])
    full_name: str = Field(..., description="ФИО", examples=["Иванов Иван Иванович"])
    role: str = Field(..., description="Роль в системе", examples=["lab_assistant"])
    is_active: bool = Field(..., description="Активна ли учетная запись", examples=[True])

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str = Field(
        ..., 
        description="JWT-токен для передачи в заголовке Authorization: Bearer <токен>",
        examples=["eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."]
    )
    token_type: str = Field(
        default="bearer", 
        description="Тип токена",
        examples=["bearer"]
    )
    role: str = Field(
        ..., 
        description="Роль авторизованного пользователя (удобно для клиента)",
        examples=["head"]
    )
    full_name: str = Field(
        ..., 
        description="ФИО авторизованного пользователя",
        examples=["Петров Петр Петрович"]
    )
