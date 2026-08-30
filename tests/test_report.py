"""Tests for CSV and plain-text report generation."""

import csv
import io

from analyzer import AssemblyAnalyzer
from analyzer.report import generate_csv, generate_text_report


def _analyze():
    return AssemblyAnalyzer().analyze("START 100\nVALUE EQU 50\nMOVER AREG, BREG\nEND\n")


def test_csv_contains_header():
    result = _analyze()
    csv_data = generate_csv(result)
    reader = csv.reader(io.StringIO(csv_data))
    rows = list(reader)
    assert rows[0] == [
        "Line Number",
        "Original Text",
        "Cleaned Text",
        "Label",
        "Operation",
        "Operands",
        "Statement Type",
        "Directive",
        "Category",
        "Description",
        "Warning",
        "Error",
    ]


def test_csv_has_row_per_source_line():
    result = _analyze()
    csv_data = generate_csv(result)
    rows = list(csv.reader(io.StringIO(csv_data)))
    assert len(rows) == result.total_lines + 1  # +1 for header


def test_csv_handles_commas_in_operands():
    # "AREG, BREG" contains a comma and must survive round-tripping.
    result = _analyze()
    csv_data = generate_csv(result)
    rows = list(csv.reader(io.StringIO(csv_data)))
    mover_row = next(r for r in rows[1:] if r[4] == "MOVER")
    assert mover_row[5] == "AREG, BREG"
    assert len(mover_row) == 12


def test_csv_contains_directive_and_symbol_data():
    result = _analyze()
    csv_data = generate_csv(result)
    rows = list(csv.reader(io.StringIO(csv_data)))
    equ_row = next(r for r in rows[1:] if r[7] == "EQU")
    assert equ_row[3] == "VALUE"  # label
    assert equ_row[5] == "50"     # operands


def test_text_report_contains_key_sections():
    result = _analyze()
    report = generate_text_report(result)
    assert "ASSEMBLY DIRECTIVE ANALYZER" in report
    assert "SUMMARY" in report
    assert "DIRECTIVE SUMMARY" in report
    assert "DETAILED LINE ANALYSIS" in report
    assert "SYMBOL TABLE" in report
    assert "LITERAL TABLE" in report
    assert "WARNINGS" in report


def test_text_report_counts_reflect_analysis():
    result = _analyze()
    report = generate_text_report(result)
    assert "Total Lines             : 4" in report
    assert "START" in report
    assert "VALUE" in report
