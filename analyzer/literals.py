"""Literal detection and LTORG literal-pool management.

A literal is a value prefixed with '=', e.g. ``='5'`` or ``=5``. Pending
literals are flushed into a pool each time LTORG is seen; any literals still
pending at the end of the program are flushed into a final implicit pool.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

# Matches a literal token (something starting with '=' up to the next whitespace).
LITERAL_RE = re.compile(r"=\S+")


@dataclass
class LiteralEntry:
    """One literal seen in the source."""

    literal: str
    line: int  # first occurrence line
    pool: int | None = None  # pool number once assigned
    status: str = "PENDING"


@dataclass
class LiteralPool:
    """A literal pool produced by an LTORG directive (or the implicit end pool)."""

    number: int
    origin_line: int | None
    origin_statement: str = "LTORG"
    literals: list[LiteralEntry] = field(default_factory=list)


class LiteralTracker:
    """Tracks unique literals and manages LTORG pools."""

    def __init__(self) -> None:
        self._by_text: dict[str, LiteralEntry] = {}
        self._order: list[LiteralEntry] = []
        self.pools: list[LiteralPool] = []

    def add_literals(self, operands: str, line: int) -> None:
        """Detect literals in an operand string and record first occurrences."""
        for match in LITERAL_RE.finditer(operands):
            text = match.group(0)
            if text not in self._by_text:
                entry = LiteralEntry(literal=text, line=line)
                self._by_text[text] = entry
                self._order.append(entry)

    def open_pool(self, origin_line: int) -> None:
        """Flush all pending literals into a new pool (triggered by LTORG)."""
        pending = [entry for entry in self._order if entry.pool is None]
        if not pending:
            return
        pool = LiteralPool(
            number=len(self.pools) + 1,
            origin_line=origin_line,
            origin_statement="LTORG",
        )
        for entry in pending:
            entry.pool = pool.number
            entry.status = "ASSIGNED"
            pool.literals.append(entry)
        self.pools.append(pool)

    def finalize(self, origin_line: int) -> None:
        """Flush any remaining pending literals (implicit pool at program end)."""
        pending = [entry for entry in self._order if entry.pool is None]
        if not pending:
            return
        pool = LiteralPool(
            number=len(self.pools) + 1,
            origin_line=origin_line,
            origin_statement="END (implicit)",
        )
        for entry in pending:
            entry.pool = pool.number
            entry.status = "ASSIGNED"
            pool.literals.append(entry)
        self.pools.append(pool)

    @property
    def entries(self) -> list[LiteralEntry]:
        """All unique literals in first-occurrence order."""
        return list(self._order)
