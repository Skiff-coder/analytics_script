import pytest
import pandas as pd
from src.analyzer import get_top, get_problem_share


def test_get_top():
    """Тест топ-N"""
    df = pd.DataFrame({
        "category": ["A", "B", "C", "A"],
        "value": [10, 20, 30, 40]
    })
    top = get_top(df, "category", "value", n=2)
    assert len(top) == 2
    assert top.iloc[0]["category"] == "A"  # 50


def test_get_problem_share():
    """Тест доли проблемных случаев"""
    df = pd.DataFrame({
        "status": ["ok", "error", "ok", "error"],
        "value": [1, 2, 3, 4]
    })
    result = get_problem_share(df, "status", "error")
    assert result["problem"] == 2
    assert result["share"] == 50.0