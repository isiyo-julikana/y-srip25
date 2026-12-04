import asyncio
import random
from datetime import date, datetime, timedelta
from passlib.context import CryptContext
from sqlalchemy import select

from app.database import async_session_maker
from app.models import User, Laboratory, Equipment, Material, UsageRequest, MaterialTransaction

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

async def seed_data():
    async with async_session_maker() as session:
        # Проверяем, есть ли уже данные (чтобы не дублировать при повторном запуске)
        result = await session.execute(select(User).limit(1))
        if result.scalar_one_or_none():
            print("База данных уже содержит данные. Наполнение отменено.")
            return

        print("Начинаем наполнение базы данных...")

        # 1. Создаем пользователей (Пароли: head123, lab123)
        head_user = User(username="head1", password_hash=pwd_context.hash("head123"), full_name="Петров Петр Петрович", role="head")
        lab_user = User(username="lab1", password_hash=pwd_context.hash("lab123"), full_name="Иванов Иван Иванович", role="lab_assistant")
        session.add_all([head_user, lab_user])
        await session.flush()

        # 2. Создаем лаборатории
        lab1 = Laboratory(name="Лаборатория микроскопии", location="каб. 101")
        lab2 = Laboratory(name="Лаборатория химии", location="каб. 202")
        lab3 = Laboratory(name="Лаборатория аналитики", location="каб. 305")
        session.add_all([lab1, lab2, lab3])
        await session.flush()

        # 3. Создаем оборудование (30+ записей)
        equipment_names = [
            ("Микроскоп", "MBS-10"), ("Центрифуга", "CM-6M"), ("Спектрометр", "SP-200"),
            ("Термостат", "TS-1"), ("Анализатор", "AN-300"), ("Весы аналитические", "WA-220"),
            ("pH-метр", "PH-50"), ("Холодильник лабораторный", "HL-400"), ("ПЦР-амплификатор", "PCR-96"),
            ("Инкубатор", "IN-50")
        ]
        statuses = ["in_use", "in_use", "in_use", "under_repair", "written_off"]
        
        equipment_list = []
        for i in range(1, 35):  # 34 записи
            name, model = random.choice(equipment_names)
            lab = random.choice([lab1, lab2, lab3])
            eq = Equipment(
                name=name,
                inventory_number=f"INV-{i:03d}",
                model=model,
                laboratory_id=lab.id,
                commissioning_date=date(2020 + random.randint(0, 5), random.randint(1, 12), random.randint(1, 28)),
                status=random.choice(statuses),
                note="Тестовые данные" if i % 5 == 0 else ""
            )
            equipment_list.append(eq)
        session.add_all(equipment_list)
        await session.flush()

        # 4. Создаем материалы
        materials = [
            Material(name="Спирт", unit="л", min_stock=5, current_stock=3),
            Material(name="Перчатки", unit="шт", min_stock=10, current_stock=50),
            Material(name="Бумага фильтровальная", unit="шт", min_stock=10, current_stock=8),
            Material(name="Реактив А", unit="мл", min_stock=100, current_stock=250),
        ]
        session.add_all(materials)
        await session.flush()

        # 5. Создаем историю заявок (для аналитики загрузки оборудования в ПР4)
        base_date = datetime.utcnow() - timedelta(days=30)
        for _ in range(15):
            eq = random.choice(equipment_list)
            start = base_date + timedelta(days=random.randint(0, 25), hours=random.randint(8, 16))
            end = start + timedelta(hours=random.randint(1, 4))
            req = UsageRequest(
                equipment_id=eq.id,
                user_id=lab_user.id,
                start_datetime=start,
                end_datetime=end,
                purpose="Учебная практика",
                status=random.choice(["approved", "completed", "pending"]),
                decided_by=head_user.id if random.choice([True, False]) else None
            )
            session.add(req)
        
        # 6. Создаем движения материалов (для аналитики расхода в ПР4)
        for _ in range(20):
            mat = random.choice(materials)
            txn = MaterialTransaction(
                material_id=mat.id,
                type="outcome",
                quantity=random.randint(1, 5),
                date=date.today() - timedelta(days=random.randint(0, 30)),
                laboratory_id=random.choice([lab1, lab2, lab3]).id,
                user_id=lab_user.id,
                note="Списание на нужды лаборатории"
            )
            session.add(txn)

        await session.commit()
        print("Успешно! База данных наполнена.")
        print("Создано пользователей: 2 (head1/head123, lab1/lab123)")
        print(f"Создано лабораторий: 3")
        print(f"Создано оборудования: {len(equipment_list)}")
        print(f"Создано материалов: {len(materials)}")

if __name__ == "__main__":
    asyncio.run(seed_data())
