import pytest
import pandas as pd
from src.cleaner import clean_dates, clean_missing_values, clean_types


def test_clean_dates():
    """Тест очистки дат"""
    df = pd.DataFrame({
        "date": ["2026-01-15", "15.01.2026", "01/15/2026", "2026/01/15"],
        "value": [1, 2, 3, 4]
    })
    df = clean_dates(df, "date")
    # Все даты должны распознаться
    assert df["date"].isna().sum() == 0


def test_clean_dates_invalid():
    """Тест очистки дат с невалидными значениями"""
    df = pd.DataFrame({
        "date": ["2026-01-15", "invalid_date", "2026/01/15"],
        "value": [1, 2, 3]
    })
    df = clean_dates(df, "date")
    # Одна дата должна стать NaT
    assert df["date"].isna().sum() == 1


def test_clean_missing_values():
    """Тест удаления пропусков"""
    df = pd.DataFrame({
        "a": [1, None, 3],
        "b": [1, 2, None]
    })
    df_clean = clean_missing_values(df, strategy="drop")
    assert len(df_clean) == 1  # Только строка без пропусков


def test_clean_types():
    """Тест приведения типов"""
    df = pd.DataFrame({
        "numeric": ["1", "2", "3", "4"],
        "category": ["A", "B", "A", "B"]
    })
    df = clean_types(df, numeric_columns=["numeric"])
    assert pd.api.types.is_numeric_dtype(df["numeric"])
    assert pd.api.types.is_categorical_dtype(df["category"])