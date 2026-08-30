"""Report generation: plain-text report and CSV export.

Both generators only depend on the standard library so the core package stays
UI- and pandas-free.
"""

from __future__ import annotations

import csv
import io

from .analyzer import AnalysisResult, DIRECTIVE_ORDER

_SEPARATOR = "=" * 74
_RULE = "-" * 74


def _safe(value) -> str:
    """Format a value for the text report."""
    if value is None or value == "":
        return "-"
    return str(value)


def generate_text_report(result: AnalysisResult) -> str:
    """Build a human-readable plain-text analysis report."""
    out: list[str] = []

    out.append(_SEPARATOR)
    out.append("ASSEMBLY DIRECTIVE ANALYZER")
    out.append("System Software - Assembler Directive Analysis")
    out.append(_SEPARATOR)
    out.append("")
    out.append(f"Source program : {result.source_name or '(pasted text)'}")
    out.append("")

    # --- Summary -----------------------------------------------------------
    out.append("SUMMARY")
    out.append(_RULE)
    out.append(f"Total Lines             : {result.total_lines}")
    out.append(f"Blank Lines             : {result.blank_line_count}")
    out.append(f"Comment Lines           : {result.comment_line_count}")
    out.append(f"Instructions            : {result.instruction_count}")
    out.append(f"Data/Declaration Stmts  : {result.data_statement_count}")
    out.append(f"Directives              : {result.directive_count}")
    out.append("")

    # --- Directive counts --------------------------------------------------
    out.append("DIRECTIVE SUMMARY")
    out.append(_RULE)
    for name in DIRECTIVE_ORDER:
        count = result.directive_counts.get(name, 0)
        out.append(f"  {name:<8}: {count}")
    out.append("")

    # --- Detailed line analysis -------------------------------------------
    out.append("DETAILED LINE ANALYSIS")
    out.append(_RULE)
    header = (
        f"{'Line':>5}  {'Type':<10} {'Label':<10} {'Operation':<10} "
        f"{'Operands':<18} {'Directive':<9} {'Category'}"
    )
    out.append(header)
    out.append(_RULE)
    for lr in result.line_results:
        line_no = str(lr.line_number)
        line_type = lr.statement_type
        label = _safe(lr.label)
        operation = _safe(lr.operation)
        operands = _safe(lr.operands)
        directive = _safe(lr.directive)
        category = _safe(lr.category)
        out.append(
            f"{line_no:>5}  {line_type:<10} {label:<10} {operation:<10} "
            f"{operands:<18} {directive:<9} {category}"
        )
    out.append("")

    # --- Directive details -------------------------------------------------
    out.append("DIRECTIVE DETAILS")
    out.append(_RULE)
    directive_lines = [lr for lr in result.line_results if lr.statement_type == "DIRECTIVE"]
    if directive_lines:
        for lr in directive_lines:
            out.append(f"  Line {lr.line_number}: {lr.directive}")
            out.append(f"    Category    : {_safe(lr.category)}")
            out.append(f"    Label       : {_safe(lr.label)}")
            out.append(f"    Operand     : {_safe(lr.operands)}")
            out.append(f"    Description : {_safe(lr.description)}")
            out.append("")
    else:
        out.append("  No directives detected.")
        out.append("")

    # --- Symbol table ------------------------------------------------------
    out.append("SYMBOL TABLE")
    out.append(_RULE)
    if result.symbol_table:
        out.append(f"  {'Symbol':<12} {'Value':<12} {'Line':>5}  {'Definition'}")
        for entry in result.symbol_table:
            out.append(
                f"  {entry.symbol:<12} {str(entry.value):<12} {entry.line:>5}  {entry.definition_type}"
            )
    else:
        out.append("  (empty - no EQU symbols defined)")
    out.append("")

    # --- Literal pools -----------------------------------------------------
    out.append("LITERAL TABLE")
    out.append(_RULE)
    if result.literal_table:
        out.append(f"  {'Literal':<12} {'Line':>5} {'Pool':>5}  {'Status'}")
        for entry in result.literal_table:
            pool = entry.pool if entry.pool is not None else "-"
            out.append(f"  {entry.literal:<12} {entry.line:>5} {str(pool):>5}  {entry.status}")
    else:
        out.append("  (no literals detected)")
    out.append("")

    out.append("LITERAL POOLS")
    out.append(_RULE)
    if result.literal_pools:
        for pool in result.literal_pools:
            literals = ", ".join(l.literal for l in pool.literals)
            out.append(f"  Pool #{pool.number} ({pool.origin_statement} at line {pool.origin_line})")
            out.append(f"    {literals}")
    else:
        out.append("  (no literal pools created)")
    out.append("")

    # --- Warnings / errors -------------------------------------------------
    out.append("WARNINGS")
    out.append(_RULE)
    if result.warnings:
        for warning in result.warnings:
            out.append(f"  - {warning}")
    else:
        out.append("  No warnings.")
    out.append("")

    if result.errors:
        out.append("ERRORS")
        out.append(_RULE)
        for error in result.errors:
            out.append(f"  - {error}")
        out.append("")

    out.append(_SEPARATOR)
    out.append("End of report")
    out.append(_SEPARATOR)

    return "\n".join(out)


CSV_HEADERS = [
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


def generate_csv(result: AnalysisResult) -> str:
    """Build the line-by-line analysis as CSV text.

    Uses the stdlib ``csv`` module so fields containing commas (e.g. operand
    lists like ``AREG, BREG``) are quoted correctly.
    """
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(CSV_HEADERS)
    for lr in result.line_results:
        writer.writerow(
            [
                lr.line_number,
                lr.original_text,
                lr.cleaned_text,
                _safe(lr.label),
                _safe(lr.operation),
                lr.operands,
                lr.statement_type,
                _safe(lr.directive),
                _safe(lr.category),
                _safe(lr.description),
                _safe(lr.warning),
                _safe(lr.error),
            ]
        )
    return buffer.getvalue()
