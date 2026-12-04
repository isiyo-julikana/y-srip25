from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import app.models

from app.api.routes import auth, equipment, materials, laboratories
from app.api.routes import auth, equipment, materials, laboratories, requests

app = FastAPI(title="АС «ЛабУчёт» API")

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
app.include_router(laboratories.router, prefix="/api/laboratories", tags=["Laboratories"])
app.include_router(requests.router, prefix="/api/requests", tags=["Requests"]) 

@app.get("/")
def read_root():
    return {"status": "ok"}
