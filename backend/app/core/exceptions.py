from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

def problem_response(
    status_code: int,
    title: str,
    detail: str,
    instance: str = None,
    type_uri: str = "about:blank",
    **extra
) -> JSONResponse:
    content = {
        "type": type_uri,
        "title": title,
        "status": status_code,
        "detail": detail,
    }
    if instance:
        content["instance"] = instance
    content.update(extra)
    
    return JSONResponse(
        status_code=status_code,
        content=content,
        media_type="application/problem+json",
    )

async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    return problem_response(
        status_code=exc.status_code,
        title=exc.detail if isinstance(exc.detail, str) else "Ошибка",
        detail=exc.detail if isinstance(exc.detail, str) else str(exc.detail),
        instance=str(request.url),
    )

async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return problem_response(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        title="Ошибка валидации данных",
        detail="Одно или несколько полей заполнены неверно",
        instance=str(request.url),
        errors=exc.errors(),
    )
