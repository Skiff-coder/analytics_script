import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from pathlib import Path
from loguru import logger
import pandas as pd
from .config import COLORS, REPORTS_DIR


def setup_style():
    """Настройка стиля графиков"""
    plt.style.use('seaborn-v0_8-whitegrid')
    plt.rcParams['figure.figsize'] = (12, 6)
    plt.rcParams['font.size'] = 11
    plt.rcParams['font.family'] = 'DejaVu Sans'


def plot_dynamics(data: pd.DataFrame, x_col: str, y_col: str, title: str, filename: str = None):
    """
    Строит график динамики

    Args:
        data: DataFrame с данными
        x_col: Колонка для оси X
        y_col: Колонка для оси Y
        title: Заголовок графика
        filename: Имя файла для сохранения (если None - только показывает)
    """
    setup_style()

    fig, ax = plt.subplots(figsize=(12, 6))

    # Определяем тип оси X (дата или строка)
    if pd.api.types.is_datetime64_any_dtype(data[x_col]):
        ax.plot(data[x_col], data[y_col], marker='o', linewidth=2, color=COLORS[0])
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d'))
        ax.xaxis.set_major_locator(mdates.DayLocator(interval=max(1, len(data) // 10)))
        plt.xticks(rotation=45)
    else:
        ax.plot(data[x_col], data[y_col], marker='o', linewidth=2, color=COLORS[0])

    ax.set_title(title, fontsize=14, fontweight='bold')
    ax.set_xlabel(x_col)
    ax.set_ylabel(y_col)
    ax.grid(True, alpha=0.3)

    plt.tight_layout()

    if filename:
        output_path = REPORTS_DIR / filename
        output_path.parent.mkdir(parents=True, exist_ok=True)
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        logger.info(f"График сохранён: {output_path}")

    plt.close(fig)


def plot_top(data: pd.DataFrame, name_col: str, value_col: str, title: str, filename: str = None):
    """
    Строит горизонтальную столбчатую диаграмму для топ-10
    """
    setup_style()

    fig, ax = plt.subplots(figsize=(10, 8))

    # Сортируем и берём топ-10
    data_sorted = data.head(10)
    data_sorted = data_sorted.sort_values(value_col, ascending=True)

    ax.barh(data_sorted[name_col], data_sorted[value_col], color=COLORS[1])

    ax.set_title(title, fontsize=14, fontweight='bold')
    ax.set_xlabel(value_col)
    ax.grid(True, alpha=0.3, axis='x')

    # Добавляем значения на планки
    for i, v in enumerate(data_sorted[value_col]):
        ax.text(v, i, f" {v:,.0f}", va='center', fontsize=10)

    plt.tight_layout()

    if filename:
        output_path = REPORTS_DIR / filename
        output_path.parent.mkdir(parents=True, exist_ok=True)
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        logger.info(f"График сохранён: {output_path}")

    plt.close(fig)


def plot_pie(data: pd.DataFrame, name_col: str, value_col: str, title: str, filename: str = None):
    """
    Строит круговую диаграмму
    """
    setup_style()

    fig, ax = plt.subplots(figsize=(10, 8))

    # Берём топ-5 для читаемости
    data_sorted = data.head(5)
    other_sum = data[value_col].sum() - data_sorted[value_col].sum()
    if other_sum > 0:
        data_sorted = pd.concat([data_sorted, pd.DataFrame({name_col: ['Остальные'], value_col: [other_sum]})])

    ax.pie(data_sorted[value_col], labels=data_sorted[name_col], autopct='%1.1f%%',
           colors=COLORS, startangle=90)

    ax.set_title(title, fontsize=14, fontweight='bold')
    ax.axis('equal')

    plt.tight_layout()

    if filename:
        output_path = REPORTS_DIR / filename
        output_path.parent.mkdir(parents=True, exist_ok=True)
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        logger.info(f"График сохранён: {output_path}")

    plt.close(fig)