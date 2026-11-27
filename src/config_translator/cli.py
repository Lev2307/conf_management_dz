"""Интерфейс командной строки транслятора."""

import argparse
import sys

from .translator import TranslateError, translate


def build_arg_parser():
    """Создает парсер аргументов командной строки."""
    parser = argparse.ArgumentParser(
        prog="config-translator",
        description=(
            "Читает учебный конфигурационный язык из stdin "
            "и записывает результат в формате TOML."
        ),
    )
    parser.add_argument(
        "-o",
        "--output",
        required=True,
        metavar="ПУТЬ",
        help="путь к выходному TOML-файлу",
    )
    return parser


def main(argv=None):
    """Точка входа: читает stdin и пишет TOML либо сообщение об ошибке."""
    args = build_arg_parser().parse_args(argv)
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")
    raw = sys.stdin.buffer.read()
    text = raw.decode("utf-8", errors="replace")
    try:
        toml_text = translate(text)
    except TranslateError as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 1
    with open(args.output, "w", encoding="utf-8") as stream:
        stream.write(toml_text)
    return 0
