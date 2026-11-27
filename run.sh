#!/usr/bin/env bash
# Запуск тестов: ./run.sh tests
# Запуск транслятора: ./run.sh (читает examples/network.conf)
set -euo pipefail
cd "$(dirname "$0")"
if [ "${1:-}" = "tests" ]; then
    python -m pytest tests
else
    python src/main.py -o out.toml < examples/network.conf
    echo "Результат записан в out.toml"
fi
