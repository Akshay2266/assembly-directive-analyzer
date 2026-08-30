"""Tests for directive detection, case handling, and false-positive avoidance."""

from analyzer import AssemblyAnalyzer


def test_all_five_directives_detected():
    source = "\n".join(
        [
            "START 100",
            "MOVER AREG, ='5'",
            "LTORG",
            "ORIGIN 500",
            "X EQU 10",
            "END",
        ]
    )
    result = AssemblyAnalyzer().analyze(source)
    assert result.directive_counts["START"] == 1
    assert result.directive_counts["END"] == 1
    assert result.directive_counts["EQU"] == 1
    assert result.directive_counts["ORIGIN"] == 1
    assert result.directive_counts["LTORG"] == 1
    assert result.directive_count == 5


def test_lowercase_directives():
    result = AssemblyAnalyzer().analyze("start 100\nend\n")
    assert result.directive_counts["START"] == 1
    assert result.directive_counts["END"] == 1


def test_uppercase_directives():
    result = AssemblyAnalyzer().analyze("START 100\nEND\n")
    assert result.directive_counts["START"] == 1
    assert result.directive_counts["END"] == 1


def test_mixed_case_directives():
    result = AssemblyAnalyzer().analyze("Start 100\neNd\nEqU 5\n")
    assert result.directive_counts["START"] == 1
    assert result.directive_counts["END"] == 1
    assert result.directive_counts["EQU"] == 1


def test_no_substring_false_positives():
    source = "FRIEND 100\nSTARTER 10\nENDLESS 5\n"
    result = AssemblyAnalyzer().analyze(source)
    assert result.directive_counts["START"] == 0
    assert result.directive_counts["END"] == 0
    assert result.directive_counts["EQU"] == 0


def test_directives_inside_comments_are_ignored():
    source = "; START 100\n; END\n; LTORG here\n"
    result = AssemblyAnalyzer().analyze(source)
    assert result.directive_counts["START"] == 0
    assert result.directive_counts["END"] == 0
    assert result.directive_counts["LTORG"] == 0


def test_directives_inside_comments_after_code_ignored():
    source = "START 100 ; END is just a comment here\nEND\n"
    result = AssemblyAnalyzer().analyze(source)
    assert result.directive_counts["START"] == 1
    assert result.directive_counts["END"] == 1


def test_original_source_text_preserved():
    source = "start 100"
    result = AssemblyAnalyzer().analyze(source)
    directive_line = result.line_results[0]
    assert directive_line.directive == "START"
    assert directive_line.original_text == "start 100"


def test_directive_metadata_populated():
    result = AssemblyAnalyzer().analyze("VALUE EQU 50\n")
    line = result.line_results[0]
    assert line.category == "Symbol Definition"
    assert line.directive == "EQU"
    assert line.description  # non-empty description
