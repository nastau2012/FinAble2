from datetime import datetime
import os


def export_excel(db, user_id, directory=None):
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill, Alignment
        from openpyxl.utils import get_column_letter
    except ImportError as e:
        raise RuntimeError(
            "Для экспорта нужен openpyxl: pip install openpyxl"
        ) from e

    if directory is None:
        directory = os.path.expanduser("~")
        # Prefer current working dir / documents on mobile-like envs
        if not os.access(directory, os.W_OK):
            directory = os.getcwd()

    os.makedirs(directory, exist_ok=True)
    filename = f"FinAble_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    path = os.path.join(directory, filename)

    wb = Workbook()
    ws = wb.active
    ws.title = "Операции"

    headers = ["Дата", "Тип", "Категория", "Сумма", "Комментарий"]
    header_fill = PatternFill("solid", fgColor="176B62")
    header_font = Font(bold=True, color="FFFFFF")
    center = Alignment(horizontal="center")

    for col, title in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=title)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = center

    rows = db.transactions(user_id)
    for i, row in enumerate(rows, 2):
        kind_label = "Доход" if row["kind"] == "income" else "Расход"
        ws.cell(row=i, column=1, value=row["date"])
        ws.cell(row=i, column=2, value=kind_label)
        ws.cell(row=i, column=3, value=row["category"])
        ws.cell(row=i, column=4, value=float(row["amount"]))
        ws.cell(row=i, column=5, value=row["comment"] or "")

    # Summary sheet
    ws2 = wb.create_sheet("Итоги")
    summary = db.summary(user_id)
    ws2["A1"] = "Показатель"
    ws2["B1"] = "Сумма"
    ws2["A1"].font = header_font
    ws2["B1"].font = header_font
    ws2["A1"].fill = header_fill
    ws2["B1"].fill = header_fill
    ws2["A2"] = "Доходы"
    ws2["B2"] = summary["income"]
    ws2["A3"] = "Расходы"
    ws2["B3"] = summary["expense"]
    ws2["A4"] = "Баланс"
    ws2["B4"] = summary["balance"]

    for sheet in (ws, ws2):
        for col in range(1, sheet.max_column + 1):
            sheet.column_dimensions[get_column_letter(col)].width = 18

    wb.save(path)
    return path
