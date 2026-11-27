"""Главная входная точка инструмента командной строки.

Запуск из корня репозитория:
    python src/main.py -o out.toml < examples/network.conf
"""

import sys

from config_translator.cli import main

if __name__ == "__main__":
    sys.exit(main())
