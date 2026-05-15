
"""
Главный файл запуска проекта.
"""

from src.analyzer import OrderAnalyzer

import config


def main():
    """
    Точка входа.
    """

    analyzer = OrderAnalyzer(
        data_dir=config.DATA_DIR,
        reports_dir=config.REPORTS_DIR,
        logs_dir=config.LOGS_DIR,
        status_column=config.STATUS_COLUMN,
        delivered_status=config.DELIVERED_STATUS,
        output_filename=config.OUTPUT_FILENAME,
        log_filename=config.LOG_FILENAME
    )

    (
        results_df,
        processed_count,
        error_count
    ) = analyzer.process_all_files()

    print("\n" + "=" * 60)
    print("РЕЗУЛЬТАТ ОБРАБОТКИ")
    print("=" * 60)

    print(
        f"Успешно обработано файлов: "
        f"{processed_count}"
    )

    print(
        f"Файлов с ошибками: "
        f"{error_count}"
    )

    if not results_df.empty:

        print("\nИтоговый отчёт:\n")

        print(
            results_df.to_string(index=False)
        )

        print(
            f"\nОтчёт сохранён в: "
            f"{config.REPORTS_DIR}"
        )

    else:

        print(
            "\nНет успешно обработанных файлов"
        )


if __name__ == "__main__":
    main()
