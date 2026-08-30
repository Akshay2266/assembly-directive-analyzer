"""Basic symbol table built from EQU directives."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Optional

# Reasonable symbol rule: starts with a letter or underscore, continues with
# letters, digits or underscores.
VALID_SYMBOL_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


@dataclass
class SymbolEntry:
    """One row of the symbol table."""

    symbol: str
    value: str
    line: int
    definition_type: str = "EQU"


class SymbolTable:
    """Ordered collection of symbols defined with EQU.

    Duplicate definitions keep the first value and emit a warning; invalid
    symbol names are recorded with a warning rather than crashing.
    """

    def __init__(self) -> None:
        self._entries: dict[str, SymbolEntry] = {}
        self.warnings: list[str] = []

    def add(self, symbol: str, value: str, line: int, definition_type: str = "EQU") -> bool:
        """Add a symbol definition.

        Returns True if a new entry was recorded. Duplicate symbols keep the
        first definition. Warnings are appended to :attr:`warnings`.
        """
        if not symbol:
            return False

        if symbol in self._entries:
            self.warnings.append(
                f"Duplicate symbol definition: {symbol} (line {line}). First definition kept."
            )
            return False

        if not VALID_SYMBOL_RE.match(symbol):
            self.warnings.append(
                f"Invalid symbol name '{symbol}' (line {line}): symbols should start with "
                "a letter or underscore and contain only letters, digits, or underscores."
            )
            # Still record it so the analyst can see what was defined.
            self._entries[symbol] = SymbolEntry(
                symbol=symbol, value=value, line=line, definition_type=definition_type
            )
            return True

        self._entries[symbol] = SymbolEntry(
            symbol=symbol, value=value, line=line, definition_type=definition_type
        )
        return True

    def get(self, symbol: str) -> Optional[SymbolEntry]:
        return self._entries.get(symbol)

    def entries(self) -> list[SymbolEntry]:
        """Return symbol entries in definition order."""
        return list(self._entries.values())

    def __len__(self) -> int:
        return len(self._entries)
