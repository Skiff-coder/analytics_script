import pytest
from src.loader import load_csv


def test_load_csv_valid():
    """Тест загрузки CSV файла"""
    df = load_csv("sales_data.csv")
    assert df is not None
    assert len(df) > 0
    assert "date" in df.columns


def test_load_csv_file_not_found():
    """Тест загрузки несуществующего файла"""
    with pytest.raises(FileNotFoundError):
        load_csv("non_existent_file.csv")