"""Тесты транслятора: все конструкции языка, вложенность и ошибки."""

import tomllib

import pytest

from config_translator import translate
from config_translator.translator import TranslateError


def to_dict(text):
    """Транслирует текст и парсит результат как TOML."""
    return tomllib.loads(translate(text))


def test_number_assignment():
    assert to_dict("answer = 42;") == {"answer": 42}


def test_negative_and_positive_numbers():
    result = to_dict("a = -17; b = +5; c = 0;")
    assert result == {"a": -17, "b": 5, "c": 0}


def test_array_of_numbers():
    result = to_dict("ports = [80; 443; 8080];")
    assert result == {"ports": [80, 443, 8080]}


def test_empty_array():
    assert to_dict("items = [];") == {"items": []}


def test_nested_array():
    result = to_dict("matrix = [[1; 2]; [3; 4]];")
    assert result == {"matrix": [[1, 2], [3, 4]]}


def test_deep_nested_array():
    result = to_dict("cube = [[[1; 2]; [3; 4]]; [[5; 6]; [7; 8]]];")
    assert result == {"cube": [[[1, 2], [3, 4]], [[5, 6], [7, 8]]]}


def test_array_with_trailing_structure_inside():
    result = to_dict("grid = [[-1; +2]; 3];")
    assert result == {"grid": [[-1, 2], 3]}


def test_constant_declaration_and_reference():
    text = "def base = 100; value = ${base};"
    assert to_dict(text) == {"value": 100}


def test_constant_used_in_array():
    text = "def step = 10; scale = [${step}; 20; ${step}];"
    assert to_dict(text) == {"scale": [10, 20, 10]}


def test_constant_array_and_nested_reference():
    text = "def pair = [1; 2]; row = [${pair}; [3; 4]];"
    assert to_dict(text) == {"row": [[1, 2], [3, 4]]}


def test_constant_references_constant_value():
    text = "def first = 1; def second = ${first}; value = ${second};"
    assert to_dict(text) == {"value": 1}


def test_single_line_comments_ignored():
    text = "% заголовок файла\nanswer = 42; % пояснение\n"
    assert to_dict(text) == {"answer": 42}


def test_underscore_and_lowercase_names():
    assert to_dict("_x = 1;") == {"_x": 1}


def test_multiple_statements():
    text = "a = 1; b = [2; 3]; def c = 4; d = ${c};"
    assert to_dict(text) == {"a": 1, "b": [2, 3], "d": 4}


def test_syntax_error_message():
    with pytest.raises(TranslateError, match="Синтаксическая ошибка"):
        translate("answer = 42")


def test_undefined_constant_error():
    with pytest.raises(TranslateError, match="не объявлена"):
        translate("value = ${missing};")


def test_duplicate_constant_error():
    with pytest.raises(TranslateError, match="уже объявлена"):
        translate("def a = 1; def a = 2;")


def test_duplicate_assignment_error():
    with pytest.raises(TranslateError, match="задан повторно"):
        translate("a = 1; a = 2;")


def test_uppercase_name_is_syntax_error():
    with pytest.raises(TranslateError, match="Синтаксическая ошибка"):
        translate("Answer = 42;")


def test_missing_semicolon_in_def():
    with pytest.raises(TranslateError, match="Синтаксическая ошибка"):
        translate("def a = 1")


def test_wrong_separator_in_array():
    with pytest.raises(TranslateError, match="Синтаксическая ошибка"):
        translate("a = [1, 2];")


def test_toml_output_format():
    text = "def one = 1; pair = [${one}; 2];"
    assert translate(text) == "pair = [1, 2]\n"
