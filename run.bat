@echo off
rem Запуск тестов: run.bat tests
rem Запуск транслятора: run.bat (читает examples\network.conf)
setlocal
cd /d "%~dp0"
if "%~1"=="tests" (
    python -m pytest tests
) else (
    python src\main.py -o out.toml < examples\network.conf
    echo Result was recorded in out.toml
)
endlocal
