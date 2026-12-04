import asyncio
from datetime import date
from sqlalchemy import select
from app.db.session import async_session_maker, engine, Base
from app.models.user import User
from app.models.laboratory import Laboratory
from app.models.equipment import Equipment
from app.models.material import Material
from app.core.security import get_password_hash

async def seed_data():

    async with async_session_maker() as db:
        result = await db.execute(select(User).limit(1))
        if result.scalar_one_or_none():
            print("Данные уже существуют. Пропускаем.")
            return

        print("Создаем пользователей...")
        head = User(username="head1", password_hash=get_password_hash("password123"), full_name="Петров П.П.", role="head")
        lab = User(username="lab1", password_hash=get_password_hash("password123"), full_name="Иванов И.И.", role="lab_assistant")
        db.add_all([head, lab])

        print("Создаем лаборатории...")
        lab1 = Laboratory(name="Лаборатория микроскопии", location="каб. 101")
        lab2 = Laboratory(name="Лаборатория химии", location="каб. 202")
        db.add_all([lab1, lab2])
        await db.flush() 

        print("Создаем материалы...")
        materials = [
            Material(name="Спирт", unit="л", min_stock=5, current_stock=3),
            Material(name="Перчатки", unit="шт", min_stock=10, current_stock=50),
        ]
        db.add_all(materials)

        print("Создаем оборудование (35 записей)...")
        statuses = ["in_use", "under_repair", "written_off"]
        equipments = []
        for i in range(1, 36):
            eq = Equipment(
                inventory_number=f"INV-{i:03}",
                name=f"Прибор {i}",
                model=f"Model-{i}X",
                laboratory_id=lab1.id if i % 2 == 0 else lab2.id,
                commissioning_date=date(2020 + (i % 5), 1, 1),
                status=statuses[i % 3],
                note="Тестовые данные" if i % 4 == 0 else None
            )
            equipments.append(eq)
        
        db.add_all(equipments)
        
        await db.commit()
        print("✅ База данных успешно наполнена!")
        print("Логин: head1, Пароль: password123")
        print("Логин: lab1, Пароль: password123")

if __name__ == "__main__":
    asyncio.run(seed_data())
