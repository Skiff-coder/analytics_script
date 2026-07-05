import pandas as pd
from loguru import logger
from .config import DATE_COLUMN, DEFAULT_DATE_FORMAT


def clean_dates(df: pd.DataFrame, date_column: str = DATE_COLUMN) -> pd.DataFrame:
    """
    Приводит даты к единому формату
    """
    if date_column not in df.columns:
        logger.warning(f"Колонка '{date_column}' не найдена, пропускаем")
        return df

    def parse_date(value):
        if pd.isna(value):
            return pd.NA

        value_str = str(value).strip()

        formats = [
            "%Y-%m-%d",
            "%d.%m.%Y",
            "%m/%d/%Y",
            "%Y/%m/%d",
            "%d-%m-%Y",
            "%Y%m%d",
            "%d.%m.%y",
            "%d/%m/%Y",
        ]

        for fmt in formats:
            try:
                return pd.to_datetime(value_str, format=fmt)
            except (ValueError, TypeError):
                continue

        try:
            return pd.to_datetime(value_str, errors='coerce')
        except:
            return pd.NA

    df[date_column] = df[date_column].apply(parse_date)

    invalid_count = df[date_column].isna().sum()
    if invalid_count > 0:
        logger.warning(f"Не удалось распознать {invalid_count} дат")

    return df


def clean_missing_values(df: pd.DataFrame, strategy: str = "drop") -> pd.DataFrame:
    """Обрабатывает пропущенные значения"""
    if strategy == "drop":
        before = len(df)
        df = df.dropna()
        logger.debug(f"Удалено {before - len(df)} строк с пропусками")

    elif strategy == "fill_mean":
        for col in df.select_dtypes(include=["float64", "int64"]).columns:
            if df[col].isna().sum() > 0:
                mean_val = df[col].mean()
                df[col] = df[col].fillna(mean_val)
                logger.debug(f"Колонка {col}: заполнено пропусков средним ({mean_val:.2f})")

    elif strategy == "fill_median":
        for col in df.select_dtypes(include=["float64", "int64"]).columns:
            if df[col].isna().sum() > 0:
                median_val = df[col].median()
                df[col] = df[col].fillna(median_val)
                logger.debug(f"Колонка {col}: заполнено пропусков медианой ({median_val})")

    elif strategy == "fill_zero":
        df = df.fillna(0)
        logger.debug("Все пропуски заполнены нулями")

    return df


def clean_types(df: pd.DataFrame, numeric_columns: list = None) -> pd.DataFrame:
    """Приводит колонки к правильным типам"""
    if numeric_columns:
        for col in numeric_columns:
            if col in df.columns:
                df[col] = df[col].astype(str).str.replace(r'[^\d.,-]', '', regex=True)
                df[col] = df[col].str.replace(',', '.')
                df[col] = pd.to_numeric(df[col], errors='coerce')
                logger.debug(f"Колонка {col} преобразована в числовой тип")

    # Категориальные колонки (исправлено для pandas 3.0)
    object_cols = df.select_dtypes(include=['object', 'string']).columns
    for col in object_cols:
        if df[col].nunique() < 20:
            df[col] = df[col].astype('category')
            logger.debug(f"Колонка {col} преобразована в категориальный тип")

    return df