"""Сквозной тест интерфейса командной строки."""

import os
import subprocess
import sys
import tomllib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAIN = os.path.join(ROOT, "src", "main.py")


def run_cli(args, stdin_text):
    """Запускает CLI-процесс и возвращает код возврата и потоки."""
    return subprocess.run(
        [sys.executable, MAIN, *args],
        input=stdin_text,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


def test_cli_writes_toml_file(tmp_path):
    output = tmp_path / "out.toml"
    process = run_cli(["-o", str(output)], "answer = 42;\n")
    assert process.returncode == 0
    with open(output, "rb") as stream:
        assert tomllib.load(stream) == {"answer": 42}


def test_cli_reports_syntax_error(tmp_path):
    output = tmp_path / "out.toml"
    process = run_cli(["-o", str(output)], "answer = 42\n")
    assert process.returncode == 1
    assert "Синтаксическая ошибка" in process.stderr


def test_cli_reports_undefined_constant(tmp_path):
    output = tmp_path / "out.toml"
    process = run_cli(["-o", str(output)], "value = ${x};\n")
    assert process.returncode == 1
    assert "не объявлена" in process.stderr
