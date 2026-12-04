from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import auth, equipment, materials

app = FastAPI(title="АС «ЛабУчёт» API",
    description="Серверная часть для учета лабораторного оборудования",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/auth", tags=["Auth"])
app.include_router(equipment.router, prefix="/api/equipment", tags=["Equipment"])
app.include_router(materials.router, prefix="/api/materials", tags=["Materials"])

@app.get("/api/health")
def health_check():
    return {"status": "ok", "message": "Сервер работает"}
