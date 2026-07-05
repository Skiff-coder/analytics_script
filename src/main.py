import sys
import pandas as pd
from pathlib import Path
from loguru import logger

from .loader import load_csv
from .cleaner import clean_dates, clean_missing_values, clean_types
from .analyzer import get_dynamics, get_top, get_problem_share, get_summary_stats, pivot_table
from .visualizer import plot_dynamics, plot_top, plot_pie
from .reporter import ReportGenerator
from .config import TOP_N, DATE_COLUMN, DATA_OUTPUT_DIR


def run_analysis(file_name: str = "sales_data.csv"):
    """
    Запускает полный анализ данных

    Args:
        file_name: Имя файла с данными
    """
    # Настройка логов
    logger.remove()
    logger.add(sys.stdout, format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{message}</cyan>", level="INFO")

    logger.info("=" * 60)
    logger.info("ЗАПУСК АНАЛИТИЧЕСКОГО СКРИПТА")
    logger.info("=" * 60)

    # 1. Загрузка
    logger.info(f"1. Загрузка данных из файла: {file_name}")
    df = load_csv(file_name)

    # 2. Очистка
    logger.info("2. Очистка данных")
    df = clean_dates(df, DATE_COLUMN)
    df = clean_types(df, numeric_columns=["sales", "quantity", "price"])
    df = clean_missing_values(df, strategy="fill_zero")

    logger.info(f"   Данные после очистки: {len(df)} строк")

    # 3. Создаём отчёт
    logger.info("3. Генерация отчёта")
    report = ReportGenerator("sales_analysis")

    # 3.1. Исходные данные
    report.add_dataframe(df, "Исходные данные", "Очищенные данные")

    # 3.2. Сводная таблица по категориям
    pivot_cat = pivot_table(df, index="category", values="sales")
    report.add_dataframe(pivot_cat, "Продажи по категориям", "Сводная таблица по категориям")

    # 3.3. Сводная таблица по регионам
    pivot_reg = pivot_table(df, index="region", values="sales")
    report.add_dataframe(pivot_reg, "Продажи по регионам", "Сводная таблица по регионам")

    # 3.4. Топ-менеджеры
    top_managers = get_top(df, "manager", "sales", n=TOP_N)
    report.add_dataframe(top_managers, "Топ-менеджеры", f"Топ-{TOP_N} менеджеров по продажам")

    # 3.5. Топ-продукты
    top_products = get_top(df, "product", "sales", n=TOP_N)
    report.add_dataframe(top_products, "Топ-продукты", f"Топ-{TOP_N} продуктов по продажам")

    # 3.6. Динамика
    dynamics = get_dynamics(df, DATE_COLUMN, "sales")

    if "daily" in dynamics and not dynamics["daily"].empty:
        report.add_dataframe(dynamics["daily"], "Динамика (дни)", "Ежедневная динамика")

    if "monthly" in dynamics and not dynamics["monthly"].empty:
        report.add_dataframe(dynamics["monthly"], "Динамика (месяцы)", "Ежемесячная динамика")

    # 3.7. Доля проблемных случаев (sales < 5)
    problem_share = get_problem_share(df, "sales", 5, "sales")
    share_df = pd.DataFrame({
        "Показатель": ["Всего продаж", "Проблемных (<5)", "Доля"],
        "Значение": [problem_share["total"], problem_share["problem"], f"{problem_share['share']:.1f}%"]
    })
    report.add_dataframe(share_df, "Проблемные случаи", "Доля продаж с количеством < 5")

    # 4. Сохраняем отчёт
    logger.info("4. Сохранение отчёта")
    report_path = report.save_report()
    logger.info(f"   Отчёт сохранён: {report_path}")

    # 5. Сохраняем CSV копию
    csv_path = DATA_OUTPUT_DIR / "cleaned_data.csv"
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(csv_path, index=False, encoding='utf-8-sig', sep=';')
    logger.info(f"   Очищенные данные сохранены: {csv_path}")

    # 6. Визуализация
    logger.info("5. Построение графиков")

    # Динамика продаж
    if "daily" in dynamics and not dynamics["daily"].empty:
        plot_dynamics(
            dynamics["daily"],
            x_col=DATE_COLUMN,
            y_col="sales",
            title="Динамика продаж по дням",
            filename="dynamics.png"
        )

    # Топ-менеджеры
    if not top_managers.empty:
        plot_top(
            top_managers,
            name_col="manager",
            value_col="sales",
            title=f"Топ-{TOP_N} менеджеров по продажам",
            filename="top_managers.png"
        )

    # Топ-продукты
    if not top_products.empty:
        plot_top(
            top_products,
            name_col="product",
            value_col="sales",
            title=f"Топ-{TOP_N} продуктов по продажам",
            filename="top_products.png"
        )

    # Доля проблемных случаев (круговая диаграмма)
    problem_df = pd.DataFrame({
        "category": ["Продажи < 5", "Продажи >= 5"],
        "count": [
            problem_share["problem"],
            problem_share["total"] - problem_share["problem"]
        ]
    })
    plot_pie(
        problem_df,
        name_col="category",
        value_col="count",
        title="Доля продаж с количеством < 5",
        filename="problem_share.png"
    )

    logger.info("6. Анализ завершён")
    logger.info("=" * 60)

    return report_path


if __name__ == "__main__":
    import sys
    file_name = sys.argv[1] if len(sys.argv) > 1 else "sales_data.csv"
    run_analysis(file_name)