from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from datetime import date
from io import BytesIO
import openpyxl
from openpyxl.styles import Font, Alignment
from docxtpl import DocxTemplate
from openpyxl.utils import get_column_letter

from app.db.session import get_db
from app.models.user import User
from app.models.material import Material, MaterialTransaction
from app.models.laboratory import Laboratory
from app.api.deps import get_current_user, require_role

router = APIRouter()

@router.get("/act-docx")
async def generate_act_docx(
    laboratory_id: int,
    date_from: date,
    date_to: date,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("head"))
):
    """Генерация Акта списания в формате DOCX по шаблону"""
    
    # 1. Получаем данные для акта (только расход)
    query = (
        select(Material.name, Material.unit, func.sum(MaterialTransaction.quantity).label('qty'))
        .join(MaterialTransaction, Material.id == MaterialTransaction.material_id)
        .where(MaterialTransaction.type == 'outcome')
        .where(MaterialTransaction.laboratory_id == laboratory_id)
        .where(MaterialTransaction.date >= date_from)
        .where(MaterialTransaction.date <= date_to)
        .group_by(Material.name, Material.unit)
    )
    result = await db.execute(query)
    items = [{"name": row.name, "unit": row.unit, "quantity": float(row.qty)} for row in result.all()]

    # Получаем название лаборатории
    lab = await db.scalar(select(Laboratory).where(Laboratory.id == laboratory_id))

    # 2. Заполняем шаблон
    doc = DocxTemplate("app/templates/act_template.docx")
    context = {
        "act_number": f"АС-{date.today().strftime('%Y%m%d')}-01",
        "date": date.today().strftime('%d.%m.%Y'),
        "laboratory_name": lab.name if lab else "Неизвестно",
        "date_from": date_from.strftime('%d.%m.%Y'),
        "date_to": date_to.strftime('%d.%m.%Y'),
        "reason": "Использование в ходе лабораторных работ",
        "responsible_person": current_user.full_name,
        "items": items
    }
    doc.render(context)

    # 3. Отдаем файл
    file_stream = BytesIO()
    doc.save(file_stream)
    file_stream.seek(0)
    
    filename = f"act_{date.today()}.docx"
    return StreamingResponse(
        file_stream, 
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )

@router.get("/consumption-xlsx")
async def generate_consumption_xlsx(
    date_from: date,
    date_to: date,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Генерация Ведомости расхода в формате XLSX"""
    
    query = (
        select(Material.name, Material.unit, func.sum(MaterialTransaction.quantity).label('qty'))
        .join(MaterialTransaction, Material.id == MaterialTransaction.material_id)
        .where(MaterialTransaction.type == 'outcome')
        .where(MaterialTransaction.date >= date_from)
        .where(MaterialTransaction.date <= date_to)
        .group_by(Material.name, Material.unit)
    )
    result = await db.execute(query)
    items = result.all()

    # Создаем Excel
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Расход материалов"

    # Стили
    font_bold = Font(bold=True)
    align_center = Alignment(horizontal='center')

    # Заголовок
    ws.merge_cells('A1:D1')
    ws['A1'] = f"Ведомость расхода материалов с {date_from} по {date_to}"
    ws['A1'].font = Font(bold=True, size=14)
    ws['A1'].alignment = align_center

    # Шапка таблицы
    headers = ["Наименование", "Ед. изм.", "Количество"]
    for col_num, header in enumerate(headers, 1):
        cell = ws.cell(row=3, column=col_num)
        cell.value = header
        cell.font = font_bold
        cell.alignment = align_center

    # Данные
    total_qty = 0
    for row_num, item in enumerate(items, 4):
        ws.cell(row=row_num, column=1, value=item.name)
        ws.cell(row=row_num, column=2, value=item.unit)
        ws.cell(row=row_num, column=3, value=float(item.qty))
        total_qty += float(item.qty)

    # Итоговая строка
    total_row = 4 + len(items)
    ws.cell(row=total_row, column=1, value="ИТОГО").font = font_bold
    ws.cell(row=total_row, column=3, value=total_qty).font = font_bold

    # Автоширина
    for i, col in enumerate(ws.columns, 1):
        max_length = 0
        for cell in col:
            if cell.value is not None:
                max_length = max(max_length, len(str(cell.value)))
        ws.column_dimensions[get_column_letter(i)].width = max_length + 4

    file_stream = BytesIO()
    wb.save(file_stream)
    file_stream.seek(0)

    filename = f"consumption_{date.today()}.xlsx"

    return StreamingResponse(
        file_stream,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )
