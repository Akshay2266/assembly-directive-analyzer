"""Tests for the assembly source parser."""

from analyzer.parser import parse_line


def test_directive_without_label():
    line = parse_line("START 100", 1)
    assert line.statement_type == "DIRECTIVE"
    assert line.label is None
    assert line.operation == "START"
    assert line.operands == "100"


def test_directive_with_label():
    line = parse_line("VALUE EQU 50", 1)
    assert line.label == "VALUE"
    assert line.operation == "EQU"
    assert line.operands == "50"


def test_instruction():
    line = parse_line("MOVER AREG, VALUE", 1)
    assert line.statement_type == "INSTRUCTION"
    assert line.label is None
    assert line.operation == "MOVER"
    assert line.operands == "AREG, VALUE"


def test_label_and_instruction():
    line = parse_line("LOOP MOVER AREG, VALUE", 1)
    assert line.label == "LOOP"
    assert line.operation == "MOVER"
    assert line.operands == "AREG, VALUE"


def test_comment_after_statement_is_stripped():
    line = parse_line("START 100 ; program begins here", 1)
    assert line.cleaned_text == "START 100"
    assert line.operation == "START"
    assert line.operands == "100"


def test_full_line_comment():
    line = parse_line("; This is a comment", 1)
    assert line.statement_type == "COMMENT"


def test_blank_line():
    line = parse_line("   ", 1)
    assert line.statement_type == "BLANK"


def test_expression_operand():
    line = parse_line("ORIGIN 500+5", 1)
    assert line.operation == "ORIGIN"
    assert line.operands == "500+5"


def test_tabs_and_extra_whitespace():
    line = parse_line("VALUE\tEQU\t\t50", 1)
    assert line.label == "VALUE"
    assert line.operation == "EQU"
    assert line.operands == "50"


def test_unknown_operation_is_not_a_directive():
    line = parse_line("FOO 200", 1)
    assert line.statement_type == "UNKNOWN"
    assert line.directive is None


def test_data_statement():
    line = parse_line("ONE DC 1", 1)
    assert line.statement_type == "DATA"
    assert line.label == "ONE"
    assert line.operation == "DC"


def test_line_number_is_preserved():
    line = parse_line("END", 42)
    assert line.line_number == 42
    assert line.original_text == "END"


def test_case_preserved_in_operation():
    line = parse_line("start 100", 1)
    assert line.operation == "start"
    assert line.statement_type == "DIRECTIVE"
