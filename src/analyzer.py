import pandas as pd
from loguru import logger
from .config import TOP_N, DATE_COLUMN


def pivot_table(df: pd.DataFrame, index: str, columns: str = None, values: str = None, aggfunc: str = "sum") -> pd.DataFrame:
    """
    Строит сводную таблицу

    Args:
        df: Исходный DataFrame
        index: Колонка для строк
        columns: Колонка для столбцов (опционально)
        values: Колонка со значениями
        aggfunc: Функция агрегации (sum, mean, count, etc.)

    Returns:
        pd.DataFrame: Сводная таблица
    """
    logger.info(f"Построение сводной таблицы: index={index}, values={values}")

    if values is None:
        # Если values не указан, считаем количество записей
        pivot = pd.pivot_table(df, index=index, columns=columns, aggfunc=aggfunc, fill_value=0)
    else:
        pivot = pd.pivot_table(df, index=index, columns=columns, values=values, aggfunc=aggfunc, fill_value=0)

    logger.info(f"Сводная таблица построена: {pivot.shape[0]} x {pivot.shape[1]}")
    return pivot


def get_dynamics(df: pd.DataFrame, date_column: str = DATE_COLUMN, value_column: str = None) -> pd.DataFrame:
    """
    Строит динамику по периодам (день, неделя, месяц)

    Args:
        df: Исходный DataFrame
        date_column: Колонка с датой
        value_column: Колонка со значениями (если None - считаем количество записей)

    Returns:
        pd.DataFrame: Динамика по дням, неделям, месяцам
    """
    if date_column not in df.columns:
        logger.error(f"Колонка {date_column} не найдена")
        return pd.DataFrame()

    # Копируем и сортируем по дате
    df_sorted = df.copy()
    df_sorted[date_column] = pd.to_datetime(df_sorted[date_column])
    df_sorted = df_sorted.sort_values(date_column)

    # Ежедневная динамика
    if value_column:
        daily = df_sorted.groupby(date_column)[value_column].sum().reset_index()
    else:
        daily = df_sorted.groupby(date_column).size().reset_index(name="count")

    # Еженедельная динамика
    df_sorted["week"] = df_sorted[date_column].dt.to_period("W")
    if value_column:
        weekly = df_sorted.groupby("week")[value_column].sum().reset_index()
    else:
        weekly = df_sorted.groupby("week").size().reset_index(name="count")
    weekly["week"] = weekly["week"].astype(str)

    # Ежемесячная динамика
    df_sorted["month"] = df_sorted[date_column].dt.to_period("M")
    if value_column:
        monthly = df_sorted.groupby("month")[value_column].sum().reset_index()
    else:
        monthly = df_sorted.groupby("month").size().reset_index(name="count")
    monthly["month"] = monthly["month"].astype(str)

    return {
        "daily": daily,
        "weekly": weekly,
        "monthly": monthly
    }


def get_top(df: pd.DataFrame, group_column: str, value_column: str, n: int = TOP_N) -> pd.DataFrame:
    """
    Получает топ-N по значению

    Args:
        df: Исходный DataFrame
        group_column: Колонка для группировки
        value_column: Колонка со значениями
        n: Количество записей в топе

    Returns:
        pd.DataFrame: Топ-N записей
    """
    logger.info(f"Расчёт топ-{n} по колонке {group_column}")

    top = df.groupby(group_column)[value_column].sum().sort_values(ascending=False).head(n).reset_index()
    top.columns = [group_column, value_column]
    top["rank"] = range(1, len(top) + 1)

    logger.info(f"Топ-{n} построен")
    return top


def get_problem_share(df: pd.DataFrame, condition_column: str, condition_value, total_column: str = None) -> dict:
    """
    Считает долю проблемных случаев

    Args:
        df: Исходный DataFrame
        condition_column: Колонка с условием
        condition_value: Значение, считающееся проблемным
        total_column: Колонка для подсчёта общей суммы (если None - считаем количество записей)

    Returns:
        dict: { "total": total, "problem": problem, "share": share_percent }
    """
    if total_column:
        total = df[total_column].sum()
        problem = df[df[condition_column] == condition_value][total_column].sum()
    else:
        total = len(df)
        problem = len(df[df[condition_column] == condition_value])

    share = (problem / total * 100) if total > 0 else 0

    logger.info(f"Доля проблемных случаев: {problem}/{total} = {share:.1f}%")

    return {
        "total": total,
        "problem": problem,
        "share": share
    }


def get_summary_stats(df: pd.DataFrame, value_column: str) -> dict:
    """
    Получает сводную статистику по колонке

    Args:
        df: Исходный DataFrame
        value_column: Колонка со значениями

    Returns:
        dict: Сводная статистика
    """
    data = df[value_column].dropna()

    return {
        "count": len(data),
        "mean": data.mean(),
        "median": data.median(),
        "min": data.min(),
        "max": data.max(),
        "std": data.std(),
        "q1": data.quantile(0.25),
        "q3": data.quantile(0.75)
    }