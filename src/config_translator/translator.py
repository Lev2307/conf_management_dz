"""Лексический и синтаксический анализ, вычисление констант, вывод в TOML."""

from lark import Lark, Token
from lark.exceptions import UnexpectedInput

from .grammar import GRAMMAR


class TranslateError(Exception):
    """Ошибка трансляции: синтаксис, константы или повторное имя."""


class _ConstEvaluator:
    """Вычисляет значения узлов дерева разбора с подстановкой констант."""

    def __init__(self):
        """Создает пустое хранилище констант."""
        self._constants = {}

    def declare(self, name, value):
        """Сохраняет константу, запрещая повторное объявление имени."""
        if name in self._constants:
            raise TranslateError(
                f"Константа '{name}' уже объявлена"
            )
        self._constants[name] = value

    def eval_value(self, node):
        """Вычисляет значение узла value: число, массив или константу."""
        if isinstance(node, Token):
            return self._eval_number(node)
        kind = node.data
        if kind == "array":
            return [self.eval_value(item) for item in node.children]
        if kind == "const_ref":
            return self._eval_const(node.children[0])
        raise TranslateError(f"Неожиданный узел '{kind}'")

    def _eval_number(self, token):
        """Преобразует токен числа в целое значение."""
        return int(token.value)

    def _eval_const(self, name_token):
        """Возвращает значение ранее объявленной константы."""
        name = name_token.value
        if name not in self._constants:
            raise TranslateError(f"Константа '{name}' не объявлена")
        return self._constants[name]


def _error_position(text, span):
    """Возвращает номер строки и столбца по смещению в тексте."""
    line = text.count("\n", 0, span) + 1
    column = span - text.rfind("\n", 0, span)
    return line, column


def _parse(text):
    """Строит дерево разбора и сообщает об ошибке с позицией."""
    parser = Lark(GRAMMAR, propagate_positions=True)
    try:
        return parser.parse(text)
    except UnexpectedInput as exc:
        span = exc.pos_in_stream
        if span is None or span < 0:
            span = len(text)
        line, column = _error_position(text, span)
        detail = f"строка {line}, столбец {column}"
        expected = getattr(exc, "expected_terminals", None)
        if expected:
            detail += f", ожидалось: {', '.join(sorted(expected))}"
        raise TranslateError(f"Синтаксическая ошибка: {detail}") from exc


def _eval_statements(tree):
    """Вычисляет объявления констант и присваивания по порядку."""
    evaluator = _ConstEvaluator()
    entries = []
    seen = set()
    for statement in tree.children:
        name, value = _eval_statement(evaluator, statement, seen)
        entries.append((name, value))
    return entries


def _eval_statement(evaluator, statement, seen):
    """Вычисляет одно объявление или присваивание."""
    kind = statement.data
    if kind == "const_decl":
        name = statement.children[0].value
        value = evaluator.eval_value(statement.children[1])
        evaluator.declare(name, value)
        return None, None
    name = statement.children[0].value
    if name in seen:
        raise TranslateError(f"Параметр '{name}' задан повторно")
    seen.add(name)
    value = evaluator.eval_value(statement.children[1])
    return name, value


def _format_toml(entries):
    """Формирует текст TOML из списка пар имя-значение."""
    lines = []
    for name, value in entries:
        lines.append(f"{name} = {_format_value(value)}")
    return "\n".join(lines) + "\n"


def _format_value(value):
    """Сериализует число или массив в синтаксисе TOML."""
    if isinstance(value, int):
        return str(value)
    inner = ", ".join(_format_value(item) for item in value)
    return f"[{inner}]"


def translate(text):
    """Преобразует текст учебного языка в текст TOML.

    Возбуждает TranslateError при синтаксической ошибке, обращении
    к необъявленной константе или повторном определении имени.
    """
    tree = _parse(text)
    entries = _eval_statements(tree)
    return _format_toml([pair for pair in entries if pair[0] is not None])
