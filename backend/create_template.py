# backend/create_template.py
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH

def create_template():
    doc = Document()
    
    # Заголовок
    title = doc.add_heading('АКТ СПИСАНИЯ МАТЕРИАЛОВ', level=1)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # Реквизиты (используем теги Jinja2)
    p = doc.add_paragraph()
    p.add_run('Номер акта: ').bold = True
    p.add_run('{{ act_number }}\n')
    p.add_run('Дата составления: ').bold = True
    p.add_run('{{ date }}\n')
    p.add_run('Лаборатория: ').bold = True
    p.add_run('{{ laboratory_name }}\n')
    p.add_run('Период: ').bold = True
    p.add_run('с {{ date_from }} по {{ date_to }}\n')
    p.add_run('Основание: ').bold = True
    p.add_run('{{ reason }}\n')

    doc.add_paragraph('Материалы, подлежащие списанию:')

    # Таблица
    table = doc.add_table(rows=1, cols=4)
    table.style = 'Table Grid'
    hdr_cells = table.rows[0].cells
    hdr_cells[0].text = '№'
    hdr_cells[1].text = 'Наименование материала'
    hdr_cells[2].text = 'Ед. изм.'
    hdr_cells[3].text = 'Количество'

    # Цикл для заполнения строк (Jinja2)
    row_cells = table.add_row().cells
    row_cells[0].text = '{% for item in items %}{{ loop.index }}'
    row_cells[1].text = '{{ item.name }}'
    row_cells[2].text = '{{ item.unit }}'
    row_cells[3].text = '{{ item.quantity }}{% endfor %}'

    doc.add_paragraph('\nОтветственное лицо: __________________ / {{ responsible_person }} /')

    doc.save('app/templates/act_template.docx')
    print("Шаблон act_template.docx успешно создан!")

if __name__ == "__main__":
    import os
    os.makedirs('app/templates', exist_ok=True)
    create_template()
