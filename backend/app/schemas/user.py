from pydantic import BaseModel, Field, ConfigDict

class UserLogin(BaseModel):
    username: str
    password: str

class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, description="Логин пользователя")
    password: str = Field(..., min_length=8, description="Пароль (мин. 8 символов)")
    full_name: str = Field(..., description="ФИО")
    role: str = Field(..., pattern="^(head|lab_assistant)$", description="Роль пользователя")

class UserResponse(BaseModel):
    id: int
    username: str
    full_name: str
    role: str
    is_active: bool

    model_config = ConfigDict(from_attributes=True)

class Token(BaseModel):
    access_token: str
    token_type: str
    role: str        
    full_name: str   
