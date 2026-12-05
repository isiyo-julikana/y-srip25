from fastapi import FastAPI, APIRouter
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

import app.models
from app.api.routes import auth, equipment, materials, laboratories, requests, analytics, documents
from app.core.exceptions import http_exception_handler, validation_exception_handler

tags_metadata = [
    {"name": "Auth", "description": "Аутентификация пользователей и выдача JWT-токенов."},
    {"name": "Equipment", "description": "Управление лабораторным оборудованием (CRUD)."},
    {"name": "Materials", "description": "Учёт материалов, поступлений и расхода."},
    {"name": "Laboratories", "description": "Справочник лабораторий."},
    {"name": "Requests", "description": "Заявки на использование оборудования и проверка пересечений."},
    {"name": "Analytics", "description": "Сводные показатели и данные для диаграмм."},
    {"name": "Documents", "description": "Генерация печатных форм (Акт DOCX, Ведомость XLSX)."},
]

app = FastAPI(
    title="АС «ЛабУчёт» API",
    version="1.0.0",
    description="""
## API для системы учёта лабораторного оборудования и материалов

Данное API разработано в рамках учебного проекта по дисциплине 
«Языки и средства разработки интернет-приложений» (Вариант А-5).

###  Аутентификация
Все защищенные эндпоинты требуют передачи заголовка `Authorization: Bearer <токен>`.
Токен можно получить, выполнив запрос `POST /api/v1/auth/login`.

###  Формат ошибок
Все ошибки возвращаются в едином формате **Problem Details (RFC 9457)** 
с типом содержимого `application/problem+json`.

###  Документация
Вы можете использовать этот интерфейс для тестирования. 
Для авторизации нажмите кнопку **Authorize** в правом верхнем углу и вставьте ваш токен.
    """,
    openapi_tags=tags_metadata,
    contact={"name": "Разработчик проекта", "email": "student@example.com"},
    license_info={"name": "MIT License", "url": "https://opensource.org/licenses/MIT"},
)

origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_exception_handler(StarletteHTTPException, http_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)

api_v1_router = APIRouter(prefix="/api/v1")

api_v1_router.include_router(auth.router, prefix="/auth", tags=["Auth"])
api_v1_router.include_router(equipment.router, prefix="/equipment", tags=["Equipment"])
api_v1_router.include_router(materials.router, prefix="/materials", tags=["Materials"])
api_v1_router.include_router(laboratories.router, prefix="/laboratories", tags=["Laboratories"])
api_v1_router.include_router(requests.router, prefix="/requests", tags=["Requests"])
api_v1_router.include_router(analytics.router, prefix="/analytics", tags=["Analytics"])
api_v1_router.include_router(documents.router, prefix="/documents", tags=["Documents"])

app.include_router(api_v1_router)


@app.get("/", tags=["System"], summary="Проверка статуса API")
def read_root():
    return {
        "status": "ok", 
        "message": "API работает. Документация доступна по адресу /docs",
        "version": "1.0.0"
    }
