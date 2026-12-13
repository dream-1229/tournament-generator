from openpyxl import load_workbook
from openpyxl.styles import Font
from pathlib import Path
import datetime

from data import cell_address

BASE_DIR = Path(__file__).resolve().parent


def create_sheet(wb, class_num, title, class_list):
    template = wb[str(class_num)]
    ws = wb.copy_worksheet(template)
    ws.title = title
    for i in range(class_num):
        ws[cell_address[class_num][i]] = class_list[i]
        cell = ws[cell_address[class_num][i]]
        cell.font = Font(size=20, bold=True)
    ws["F1"] = title
    return ws


def create_excel_file(tournament_results):
    template_path = BASE_DIR / "tornament_standard.xlsx"
    wb = load_workbook(template_path)

    created_sheet_names = set()

    for result in tournament_results:
        sport_name = result["name"]
        class_list = result["class_list"]
        class_num = result["class_num"]

        if sport_name in created_sheet_names:
            raise ValueError(f"種目名「{sport_name}」が重複しています。")

        if sport_name in wb.sheetnames:
            raise ValueError(f"シート名「{sport_name}」はテンプレートの予約名と重複しています。")

        create_sheet(wb, class_num, sport_name, class_list)
        created_sheet_names.add(sport_name)

    keep_sheets = created_sheet_names

    for sheet_name in wb.sheetnames[:]:
        if sheet_name not in keep_sheets:
            del wb[sheet_name]

    now = datetime.datetime.now()
    save_dir = BASE_DIR / "ExcelFile"
    save_dir.mkdir(parents=True, exist_ok=True)
    filename = now.strftime("%y%m%d_%H%M%S.xlsx")
    save_path = save_dir / filename
    wb.save(save_path)

    return save_path
