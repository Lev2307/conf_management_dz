"""Грамматика учебного конфигурационного языка в формате Lark."""

GRAMMAR = r"""
    start: _statement*

    _statement: const_decl | assign

    const_decl: "def" NAME "=" value ";"
    assign: NAME "=" value ";"

    ?value: NUMBER | array | const_ref

    const_ref: "${" NAME "}"

    array: "[" (value (";" value)*)? "]"

    NAME: /[_a-z]+/
    NUMBER: /[+-]?\d+/

    COMMENT: /%.*/
    %ignore COMMENT
    %import common.WS
    %ignore WS
"""
