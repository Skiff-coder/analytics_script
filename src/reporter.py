import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils.dataframe import dataframe_to_rows
from pathlib import Path
from loguru import logger
from datetime import datetime
from .config import REPORTS_DIR, DATA_OUTPUT_DIR


class ReportGenerator:
    def __init__(self, name: str = "report"):
        self.name = name
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.report_dir = REPORTS_DIR / f"{name}_{self.timestamp}"
        self.report_dir.mkdir(parents=True, exist_ok=True)

        # Создаём Excel воркбук
        self.wb = Workbook()
        self.wb.remove(self.wb.active)  # Удаляем дефолтный лист

    def add_dataframe(self, df: pd.DataFrame, sheet_name: str, title: str = None):
        """Добавляет DataFrame как лист в Excel"""
        ws = self.wb.create_sheet(title=sheet_name[:31])  # Excel ограничение на 31 символ

        # Если есть заголовок, добавляем его
        row = 1
        if title:
            ws.cell(row=row, column=1, value=title)
            ws.cell(row=row, column=1).font = Font(size=14, bold=True)
            row += 1

        # Записываем данные
        for r_idx, row_data in enumerate(dataframe_to_rows(df, index=True, header=True), start=row):
            for c_idx, value in enumerate(row_data, start=1):
                cell = ws.cell(row=r_idx, column=c_idx, value=value)

                # Стилизация заголовков
                if r_idx == row:
                    cell.font = Font(bold=True)
                    cell.alignment = Alignment(horizontal='center')
                    cell.fill = PatternFill(start_color="D3D3D3", end_color="D3D3D3", fill_type="solid")

        # Автоширина колонок
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                if cell.value:
                    try:
                        max_length = max(max_length, len(str(cell.value)))
                    except:
                        pass
            ws.column_dimensions[column_letter].width = min(max_length + 2, 50)

        logger.info(f"Лист '{sheet_name}' добавлен в отчёт")

    def save_report(self) -> str:
        """Сохраняет отчёт в Excel"""
        output_path = self.report_dir / f"{self.name}_{self.timestamp}.xlsx"
        self.wb.save(output_path)
        logger.info(f"Отчёт сохранён: {output_path}")
        return str(output_path)

    def save_csv(self, df: pd.DataFrame, filename: str) -> str:
        """Сохраняет DataFrame как CSV"""
        output_path = self.report_dir / filename
        df.to_csv(output_path, index=False, encoding='utf-8-sig', sep=';')
        logger.info(f"CSV сохранён: {output_path}")
        return str(output_path)