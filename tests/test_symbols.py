"""Tests for symbol table handling around EQU directives."""

from analyzer import AssemblyAnalyzer


def test_single_equ_creates_symbol():
    result = AssemblyAnalyzer().analyze("START 100\nVALUE EQU 50\nEND\n")
    assert len(result.symbol_table) == 1
    entry = result.symbol_table[0]
    assert entry.symbol == "VALUE"
    assert entry.value == "50"
    assert entry.line == 2
    assert entry.definition_type == "EQU"


def test_multiple_equ_creates_symbols():
    source = "MAX EQU 100\nMIN EQU 10\nCOUNT EQU 5\n"
    result = AssemblyAnalyzer().analyze(source)
    assert len(result.symbol_table) == 3
    symbols = {entry.symbol: entry.value for entry in result.symbol_table}
    assert symbols == {"MAX": "100", "MIN": "10", "COUNT": "5"}


def test_duplicate_equ_warns_and_keeps_first():
    source = "VALUE EQU 50\nVALUE EQU 100\n"
    result = AssemblyAnalyzer().analyze(source)
    assert len(result.symbol_table) == 1
    assert result.symbol_table[0].value == "50"
    assert any("Duplicate symbol definition: VALUE" in w for w in result.warnings)


def test_equ_without_label_warns():
    result = AssemblyAnalyzer().analyze("EQU 50\n")
    assert len(result.symbol_table) == 0
    assert any("no valid symbol" in w.lower() for w in result.warnings)


def test_equ_without_value_warns():
    result = AssemblyAnalyzer().analyze("VALUE EQU\n")
    assert len(result.symbol_table) == 0
    assert any("value/expression operand" in w for w in result.warnings)


def test_invalid_symbol_warns_but_does_not_crash():
    result = AssemblyAnalyzer().analyze("1BAD EQU 5\n")
    assert any("Invalid symbol name" in w for w in result.warnings)


def test_equ_value_expression_preserved_as_text():
    result = AssemblyAnalyzer().analyze("BASE EQU 4*8\n")
    assert result.symbol_table[0].value == "4*8"
