import pandas as pd
from pathlib import Path
from loguru import logger
from .config import DATA_INPUT_DIR


def load_csv(file_name: str, encoding: str = "utf-8-sig") -> pd.DataFrame:
    """
    Загружает CSV файл из папки data/input

    Args:
        file_name: Имя файла (например, "sales_data.csv")
        encoding: Кодировка файла

    Returns:
        pd.DataFrame: Загруженные данные
    """
    file_path = DATA_INPUT_DIR / file_name

    if not file_path.exists():
        logger.error(f"Файл не найден: {file_path}")
        raise FileNotFoundError(f"Файл не найден: {file_path}")

    logger.info(f"Загрузка файла: {file_path}")

    try:
        df = pd.read_csv(file_path, encoding=encoding)
        logger.info(f"Загружено {len(df)} строк, {len(df.columns)} колонок")
        return df
    except Exception as e:
        logger.error(f"Ошибка загрузки файла: {e}")
        raise


def load_excel(file_name: str, sheet_name: str = 0) -> pd.DataFrame:
    """Загружает Excel файл из папки data/input"""
    file_path = DATA_INPUT_DIR / file_name

    if not file_path.exists():
        logger.error(f"Файл не найден: {file_path}")
        raise FileNotFoundError(f"Файл не найден: {file_path}")

    logger.info(f"Загрузка Excel файла: {file_path}")

    try:
        df = pd.read_excel(file_path, sheet_name=sheet_name)
        logger.info(f"Загружено {len(df)} строк, {len(df.columns)} колонок")
        return df
    except Exception as e:
        logger.error(f"Ошибка загрузки Excel файла: {e}")
        raise