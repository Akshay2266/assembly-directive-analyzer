"""High-level analyzer orchestrating parsing, symbol, and literal analysis."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from .directives import DIRECTIVES
from .literals import LiteralTracker
from .parser import (
    ST_BLANK,
    ST_COMMENT,
    ST_DATA,
    ST_DIRECTIVE,
    ST_INSTRUCTION,
    ST_UNKNOWN,
    LineResult,
    parse_line,
)
from .symbols import SymbolEntry, SymbolTable

# Display order of directive counts.
DIRECTIVE_ORDER = ("START", "END", "EQU", "ORIGIN", "LTORG")


@dataclass
class AnalysisResult:
    """Top-level result of analyzing one assembly source program."""

    source: str
    source_name: Optional[str] = None
    total_lines: int = 0
    blank_line_count: int = 0
    comment_line_count: int = 0
    instruction_count: int = 0
    data_statement_count: int = 0
    directive_count: int = 0
    directive_counts: dict[str, int] = field(default_factory=dict)
    line_results: list[LineResult] = field(default_factory=list)
    symbol_table: list[SymbolEntry] = field(default_factory=list)
    literal_table: list = field(default_factory=list)
    literal_pools: list = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)


class AssemblyAnalyzer:
    """Analyzes an assembly source program for assembler directives.

    The analyzer is independent of any UI and can be used from tests::

        result = AssemblyAnalyzer().analyze(source_code)
    """

    def analyze(self, source: str, source_name: Optional[str] = None) -> AnalysisResult:
        """Analyze ``source`` and return an :class:`AnalysisResult`."""
        source = source or ""
        lines = source.splitlines()

        result = AnalysisResult(source=source, source_name=source_name, total_lines=len(lines))
        symbol_table = SymbolTable()
        literals = LiteralTracker()
        directive_counts = {name: 0 for name in DIRECTIVE_ORDER}
        found_directives: set[str] = set()

        for index, line in enumerate(lines, start=1):
            parsed = parse_line(line, index)
            result.line_results.append(parsed)

            if parsed.statement_type == ST_BLANK:
                result.blank_line_count += 1
                continue

            if parsed.statement_type == ST_COMMENT:
                result.comment_line_count += 1
                continue

            # Literal detection applies to any real statement's operand text.
            if parsed.operands:
                literals.add_literals(parsed.operands, index)

            if parsed.statement_type == ST_DIRECTIVE:
                self._process_directive(
                    parsed, result, symbol_table, literals, directive_counts, found_directives
                )
            elif parsed.statement_type == ST_INSTRUCTION:
                result.instruction_count += 1
            elif parsed.statement_type == ST_DATA:
                result.data_statement_count += 1
            elif parsed.statement_type == ST_UNKNOWN:
                if parsed.operation:
                    parsed.warning = f"Unsupported/unknown operation: {parsed.operation}"
                else:
                    parsed.warning = f"No operation found on line {index}."
                result.warnings.append(parsed.warning)

        # Flush any literals still pending at the end of the program.
        literals.finalize(result.total_lines + 1)

        result.warnings.extend(symbol_table.warnings)
        self._add_program_level_warnings(result, found_directives)

        result.directive_counts = directive_counts
        result.symbol_table = symbol_table.entries()
        result.literal_table = literals.entries
        result.literal_pools = literals.pools

        return result

    @staticmethod
    def _process_directive(
        parsed: LineResult,
        result: AnalysisResult,
        symbol_table: SymbolTable,
        literals: LiteralTracker,
        directive_counts: dict[str, int],
        found_directives: set[str],
    ) -> None:
        """Apply directive metadata, validation, and side effects."""
        name = parsed.operation.upper()
        info = DIRECTIVES[name]

        parsed.directive = name
        parsed.category = info.category
        parsed.description = info.description

        directive_counts[name] += 1
        result.directive_count += 1
        found_directives.add(name)

        line_warnings: list[str] = []

        # Operand-policy validation.
        if info.operand_policy == "optional" and not parsed.operands:
            line_warnings.append("START directive is missing its starting-address operand.")
        elif info.operand_policy == "forbidden" and parsed.operands:
            line_warnings.append("END directive normally has no operand.")
        elif info.operand_policy == "required" and not parsed.operands:
            line_warnings.append(f"{name} directive requires an operand.")
        elif info.operand_policy == "none" and parsed.operands:
            line_warnings.append("LTORG directive does not require an operand.")

        # Symbol table updates for EQU.
        if name == "EQU":
            if not parsed.label:
                line_warnings.append("EQU statement has no valid symbol label.")
            elif not parsed.operands:
                line_warnings.append("EQU statement requires a value/expression operand.")
            else:
                symbol_table.add(parsed.label, parsed.operands, parsed.line_number, "EQU")

        # Literal pool handling for LTORG.
        if name == "LTORG":
            literals.open_pool(parsed.line_number)

        if line_warnings:
            parsed.warning = "; ".join(line_warnings)
            result.warnings.append(parsed.warning)

    @staticmethod
    def _add_program_level_warnings(result: AnalysisResult, found_directives: set[str]) -> None:
        """Add warnings that span the whole program (missing START/END, none found)."""
        has_statements = (
            result.total_lines - result.blank_line_count - result.comment_line_count
        ) > 0
        if not has_statements:
            return
        if not found_directives:
            result.warnings.append("No assembler directives detected in the source.")
        if "START" not in found_directives:
            result.warnings.append("START directive not found.")
        if "END" not in found_directives:
            result.warnings.append("END directive not found.")
