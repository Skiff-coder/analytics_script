from pathlib import Path

# Пути
BASE_DIR = Path(__file__).parent.parent
DATA_INPUT_DIR = BASE_DIR / "data" / "input"
DATA_OUTPUT_DIR = BASE_DIR / "data" / "output"
REPORTS_DIR = BASE_DIR / "reports"

# Параметры отчёта
TOP_N = 10
DATE_COLUMN = "date"
DEFAULT_DATE_FORMAT = "%Y-%m-%d"

# Цвета для графиков
COLORS = ["#2E86AB", "#A23B72", "#F18F01", "#C73E1D", "#6A994E"]