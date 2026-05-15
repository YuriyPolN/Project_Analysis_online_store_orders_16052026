
"""
Модуль анализатора заказов интернет-магазина.

Функциональность:
- пакетная обработка CSV;
- фильтрация Delivered заказов;
- расчёт метрик;
- логирование ошибок;
- устойчивость к повреждённым файлам.
"""

import os
import logging
import pandas as pd


class OrderAnalyzer:
    """
    Класс для анализа заказов интернет-магазина.
    """

    REQUIRED_COLUMNS = [
        "order_id",
        "status",
        "total_amount"
    ]

    def __init__(
        self,
        data_dir,
        reports_dir,
        logs_dir,
        status_column,
        delivered_status,
        output_filename,
        log_filename
    ):

        self.data_dir = data_dir
        self.reports_dir = reports_dir
        self.logs_dir = logs_dir

        self.status_column = status_column
        self.delivered_status = delivered_status

        self.output_filename = output_filename
        self.log_filename = log_filename

        # Настройка логирования
        self.logger = self.setup_logger()

    def setup_logger(self):
        """
        Настройка логирования.
        """

        log_path = os.path.join(
            self.logs_dir,
            self.log_filename
        )

        logger = logging.getLogger("order_analyzer")

        logger.setLevel(logging.INFO)

        # Удаляем старые handlers
        if logger.handlers:
            logger.handlers.clear()

        formatter = logging.Formatter(
            "%(asctime)s - %(levelname)s - %(message)s"
        )

        file_handler = logging.FileHandler(
            log_path,
            encoding="utf-8"
        )

        file_handler.setFormatter(formatter)

        logger.addHandler(file_handler)

        return logger

    def load_file(self, file_path):
        """
        Загрузка CSV-файла.
        """

        try:

            df = pd.read_csv(file_path)

            # Проверка пустого файла
            if df.empty:
                raise ValueError("Файл пуст")

            # Проверка обязательных колонок
            missing_columns = [
                col
                for col in self.REQUIRED_COLUMNS
                if col not in df.columns
            ]

            if missing_columns:
                raise ValueError(
                    f"Отсутствуют колонки: "
                    f"{missing_columns}"
                )

            return df

        except Exception as error:

            self.logger.error(
                f"Ошибка загрузки файла "
                f"{os.path.basename(file_path)}: "
                f"{error}"
            )

            return None

    def filter_delivered_orders(self, df):
        """
        Оставляем только Delivered заказы.
        """

        df[self.status_column] = (
            df[self.status_column]
            .astype(str)
            .str.strip()
        )

        delivered_df = df[
            df[self.status_column]
            == self.delivered_status
        ].copy()

        return delivered_df

    def validate_total_amount(
        self,
        df,
        file_name
    ):
        """
        Проверка total_amount.

        Если есть нечисловые значения —
        файл считается повреждённым.
        """

        df["total_amount"] = pd.to_numeric(
            df["total_amount"],
            errors="coerce"
        )

        invalid_rows = (
            df["total_amount"]
            .isna()
            .sum()
        )

        if invalid_rows > 0:

            raise ValueError(
                f"Файл {file_name} содержит "
                f"{invalid_rows} некорректных "
                f"значений total_amount"
            )

        return df

    def calculate_metrics(
        self,
        df,
        file_name
    ):
        """
        Расчёт метрик.
        """

        metrics = {
            "file_name": file_name,

            "order_count": len(df),

            "revenue": round(
                df["total_amount"].sum(),
                2
            ),

            "avg_order_value": round(
                df["total_amount"].mean(),
                2
            )
        }

        return metrics

    def process_file(self, file_path):
        """
        Полная обработка одного файла.
        """

        file_name = os.path.basename(file_path)

        try:

            # Загрузка файла
            df = self.load_file(file_path)

            if df is None:
                return None

            # Фильтрация Delivered
            delivered_df = (
                self.filter_delivered_orders(df)
            )

            # Если Delivered заказов нет
            if delivered_df.empty:

                self.logger.warning(
                    f"Нет Delivered заказов "
                    f"в файле {file_name}"
                )

                return None

            # Проверка total_amount
            delivered_df = (
                self.validate_total_amount(
                    delivered_df,
                    file_name
                )
            )

            # Расчёт метрик
            metrics = self.calculate_metrics(
                delivered_df,
                file_name
            )

            return metrics

        except Exception as error:

            self.logger.error(
                f"Ошибка обработки файла "
                f"{file_name}: "
                f"{error}"
            )

            return None

    def process_all_files(self):
        """
        Обработка всех CSV-файлов.
        """

        csv_files = [
            file
            for file in os.listdir(self.data_dir)
            if file.endswith(".csv")
        ]

        results = []

        processed_count = 0
        error_count = 0

        for file_name in csv_files:

            file_path = os.path.join(
                self.data_dir,
                file_name
            )

            metrics = self.process_file(
                file_path
            )

            if metrics:

                results.append(metrics)
                processed_count += 1

            else:

                error_count += 1

        result_df = pd.DataFrame(results)

        # Сохраняем отчёт
        if not result_df.empty:

            output_path = os.path.join(
                self.reports_dir,
                self.output_filename
            )

            result_df.to_csv(
                output_path,
                index=False
            )

        return (
            result_df,
            processed_count,
            error_count
        )
