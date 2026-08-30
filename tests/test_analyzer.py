"""Integration tests over the sample programs plus validation edge cases."""

import pathlib

from analyzer import AssemblyAnalyzer

SAMPLES = pathlib.Path(__file__).resolve().parents[1] / "samples"


def _sample(name: str) -> str:
    return (SAMPLES / f"{name}.asm").read_text(encoding="utf-8")


# --- Sample program integration --------------------------------------------

def test_sample_complete_directive_counts():
    result = AssemblyAnalyzer().analyze(_sample("sample_complete"))
    assert result.directive_counts == {"START": 1, "END": 1, "EQU": 1, "ORIGIN": 1, "LTORG": 1}
    assert result.directive_count == 5


def test_sample_complete_symbol_and_literals():
    result = AssemblyAnalyzer().analyze(_sample("sample_complete"))
    assert [e.symbol for e in result.symbol_table] == ["VALUE"]
    literals = {e.literal for e in result.literal_table}
    assert literals == {"='5'", "='10'"}
    assert len(result.literal_pools) == 1


def test_sample_symbols_directive_counts():
    result = AssemblyAnalyzer().analyze(_sample("sample_symbols"))
    assert result.directive_counts == {"START": 1, "END": 1, "EQU": 3, "ORIGIN": 1, "LTORG": 0}
    assert result.directive_count == 6


def test_sample_symbols_symbol_table():
    result = AssemblyAnalyzer().analyze(_sample("sample_symbols"))
    symbols = {e.symbol: e.value for e in result.symbol_table}
    assert symbols == {"MAX": "100", "MIN": "10", "COUNT": "5"}


def test_sample_basic_directive_counts():
    result = AssemblyAnalyzer().analyze(_sample("sample_basic"))
    assert result.directive_counts == {"START": 1, "END": 1, "EQU": 2, "ORIGIN": 0, "LTORG": 0}


def test_sample_invalid_warns_about_duplicate():
    result = AssemblyAnalyzer().analyze(_sample("sample_invalid"))
    assert result.directive_counts["START"] == 1
    assert result.directive_counts["EQU"] == 2
    assert result.directive_counts["END"] == 1
    assert any("Duplicate symbol definition: VALUE" in w for w in result.warnings)


def test_sample_invalid_unknown_operation_not_a_directive():
    result = AssemblyAnalyzer().analyze(_sample("sample_invalid"))
    foo_line = next(l for l in result.line_results if l.label == "FOO")
    assert foo_line.statement_type == "UNKNOWN"
    assert foo_line.directive is None


# --- Edge cases / validation ------------------------------------------------

def test_empty_source():
    result = AssemblyAnalyzer().analyze("")
    assert result.total_lines == 0
    assert result.directive_count == 0
    assert result.line_results == []


def test_only_comments():
    result = AssemblyAnalyzer().analyze("; hi\n; there\n")
    assert result.comment_line_count == 2
    assert result.directive_count == 0


def test_only_blank_lines():
    result = AssemblyAnalyzer().analyze("\n\n\n")
    assert result.blank_line_count == 3
    assert result.directive_count == 0


def test_no_directives():
    result = AssemblyAnalyzer().analyze("MOVER AREG, BREG\nADD AREG, BREG\n")
    assert result.directive_count == 0
    assert result.instruction_count == 2
    assert any("No assembler directives detected" in w for w in result.warnings)


def test_missing_start_and_end_warnings():
    result = AssemblyAnalyzer().analyze("MOVER AREG, BREG\n")
    warnings = " | ".join(result.warnings)
    assert "START directive not found" in warnings
    assert "END directive not found" in warnings


def test_missing_or_operand_warning():
    result = AssemblyAnalyzer().analyze("ORIGIN\n")
    assert any("requires an operand" in w for w in result.warnings)


def test_missing_start_operand_warning():
    result = AssemblyAnalyzer().analyze("START\nEND\n")
    assert any("starting-address operand" in w for w in result.warnings)


def test_unknown_operation_warning():
    result = AssemblyAnalyzer().analyze("XYZ 100\n")
    assert result.line_results[0].statement_type == "UNKNOWN"
    assert any("Unsupported/unknown operation" in w for w in result.warnings)


def test_modify_source_updates_counts():
    analyzer = AssemblyAnalyzer()
    before = analyzer.analyze("START 100\nEND\n")
    after = analyzer.analyze("START 500\nEND\n")
    # Directive counts identical, but the operand reflects the change.
    before_op = next(l for l in before.line_results if l.directive == "START").operands
    after_op = next(l for l in after.line_results if l.directive == "START").operands
    assert before_op == "100"
    assert after_op == "500"


def test_many_lines_do_not_crash():
    lines = [f"V{i} EQU {i}" for i in range(500)]
    source = "\n".join(lines)
    result = AssemblyAnalyzer().analyze(source)
    assert len(result.symbol_table) == 500
