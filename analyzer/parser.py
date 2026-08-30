"""Line-by-line parsing of assembly source into structured statements.

The parser is deliberately simple: it strips comments, recognizes blank and
comment-only lines, then splits each remaining line into label / operation /
operand fields. It does not attempt to be a complete assembler tokenizer.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .directives import (
    DATA_DIRECTIVES,
    DIRECTIVES,
    KNOWN_INSTRUCTIONS,
    KNOWN_OPERATIONS,
)

# Statement types.
ST_DIRECTIVE = "DIRECTIVE"
ST_INSTRUCTION = "INSTRUCTION"
ST_DATA = "DATA"
ST_COMMENT = "COMMENT"
ST_BLANK = "BLANK"
ST_UNKNOWN = "UNKNOWN"


@dataclass
class LineResult:
    """Result of parsing and analyzing a single source line."""

    line_number: int
    original_text: str
    cleaned_text: str
    label: Optional[str] = None
    operation: Optional[str] = None
    operands: str = ""
    statement_type: str = ST_UNKNOWN
    directive: Optional[str] = None
    category: Optional[str] = None
    description: Optional[str] = None
    warning: Optional[str] = None
    error: Optional[str] = None


def strip_comment(line: str) -> str:
    """Return the line text before the first ';' comment marker."""
    if ";" in line:
        return line.split(";", 1)[0]
    return line


def _classify(operation: str) -> str:
    """Map an operation mnemonic to a statement type."""
    op = operation.upper()
    if op in DIRECTIVES:
        return ST_DIRECTIVE
    if op in KNOWN_INSTRUCTIONS:
        return ST_INSTRUCTION
    if op in DATA_DIRECTIVES:
        return ST_DATA
    return ST_UNKNOWN


def parse_line(line: str, line_number: int) -> LineResult:
    """Parse a single source line into a :class:`LineResult`.

    Strategy:
      1. Strip comments and whitespace.
      2. If the line is blank, classify as BLANK.
      3. If the line starts with ';', classify as COMMENT.
      4. Otherwise split on whitespace: if the first token is a known
         operation/directive it is the operation; otherwise it is a label and
         the second token is the operation. Everything after the operation is
         preserved as operand text.
    """
    original = line.rstrip("\n")
    stripped = original.strip()

    result = LineResult(line_number=line_number, original_text=original, cleaned_text="")

    if not stripped:
        result.statement_type = ST_BLANK
        return result

    if stripped.startswith(";"):
        result.statement_type = ST_COMMENT
        result.cleaned_text = stripped
        return result

    cleaned = strip_comment(stripped).strip()
    result.cleaned_text = cleaned

    if not cleaned:
        # Only reachable if a line's statement part collapses to nothing.
        result.statement_type = ST_BLANK
        return result

    tokens = cleaned.split()
    first = tokens[0]

    if first.upper() in KNOWN_OPERATIONS:
        # First token is an operation/directive -> no label.
        result.operation = first
        result.operands = " ".join(tokens[1:])
    else:
        # First token is a label.
        result.label = first
        if len(tokens) >= 2:
            result.operation = tokens[1]
            result.operands = " ".join(tokens[2:])
        else:
            result.operation = None

    if result.operation is None:
        result.statement_type = ST_UNKNOWN
    else:
        result.statement_type = _classify(result.operation)

    return result
