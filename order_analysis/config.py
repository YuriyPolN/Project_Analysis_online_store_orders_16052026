
"""
Конфигурационный файл проекта.
Содержит все основные настройки.
"""

import os

# Корневая папка проекта
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Пути к папкам
DATA_DIR = os.path.join(BASE_DIR, "data")
REPORTS_DIR = os.path.join(BASE_DIR, "reports")
LOGS_DIR = os.path.join(BASE_DIR, "logs")

# Названия файлов
OUTPUT_FILENAME = "summary_report.csv"
LOG_FILENAME = "errors.log"

# Настройки фильтрации
STATUS_COLUMN = "status"
DELIVERED_STATUS = "Delivered"

# Создаём папки автоматически
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(REPORTS_DIR, exist_ok=True)
os.makedirs(LOGS_DIR, exist_ok=True)
