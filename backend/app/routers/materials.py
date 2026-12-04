from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app import models, schemas
from app.database import get_db

router = APIRouter(prefix="/api/materials", tags=["Материалы"])

@router.post("/{material_id}/transactions", status_code=201)
async def create_material_transaction(
    material_id: int,
    transaction_data: dict, 
    db: AsyncSession = Depends(get_db)
):
    """
    Регистрация движения материала.
    Требование: операции, изменяющие несколько таблиц, в одной транзакции.
    """
    tx_type = transaction_data.get("type")
    qty = transaction_data.get("quantity")

    if qty <= 0:
        raise HTTPException(status_code=422, detail="Количество должно быть больше нуля")

    
    # 1. Получаем материалa
    result = await db.execute(select(models.Material).where(models.Material.id == material_id))
    material = result.scalars().first()
    
    if not material:
        raise HTTPException(status_code=404, detail="Материал не найден")
        
    # 2. Проверяем остаток при списании
    if tx_type == 'outcome' and material.current_stock < qty:
        raise HTTPException(status_code=422, detail="Недостаточно материала на складе")

    try:
        # 3. Создаем запись о движении
        new_tx = models.MaterialTransaction(
            material_id=material_id,
            type=tx_type,
            quantity=qty,
            date=date.today(),
            # ... другие поля
        )
        db.add(new_tx)

        # 4. Обновляем остаток
        if tx_type == 'income':
            material.current_stock += qty
        else:
            material.current_stock -= qty
            
        # Фиксируем ОБЕ операции одной транзакцией
        await db.commit()
        return {"status": "success", "new_stock": material.current_stock}
        
    except Exception as e:
        await db.rollback() # Откатываем всё при ошибке
        raise HTTPException(status_code=500, detail="Ошибка при сохранении движения")
