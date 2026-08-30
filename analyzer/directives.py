"""Centralized definitions of the supported assembler directives and known operations.

Keeping all directive metadata in one place avoids hardcoding classification
logic throughout the parser, analyzer, and UI.
"""

from dataclasses import dataclass

# Operand policies used for validation.
OPERAND_OPTIONAL = "optional"    # operand allowed, warn if missing (START)
OPERAND_REQUIRED = "required"    # operand required, warn if missing (EQU, ORIGIN)
OPERAND_FORBIDDEN = "forbidden"  # operand not expected, warn if present (END)
OPERAND_NONE = "none"            # no operand at all (LTORG)


@dataclass(frozen=True)
class DirectiveInfo:
    """Metadata describing one supported assembler directive."""

    name: str
    category: str
    description: str
    operand_policy: str


# The five officially supported directives of the analyzer.
DIRECTIVES: dict[str, DirectiveInfo] = {
    "START": DirectiveInfo(
        name="START",
        category="Program Initialization",
        description=(
            "Marks the beginning of the assembly source program and optionally "
            "specifies the starting (origin) address."
        ),
        operand_policy=OPERAND_OPTIONAL,
    ),
    "END": DirectiveInfo(
        name="END",
        category="Program Termination",
        description="Marks the end of the assembly source program.",
        operand_policy=OPERAND_FORBIDDEN,
    ),
    "EQU": DirectiveInfo(
        name="EQU",
        category="Symbol Definition",
        description=(
            "Associates a symbol (label) with a constant value or expression. "
            "Used to build the symbol table."
        ),
        operand_policy=OPERAND_REQUIRED,
    ),
    "ORIGIN": DirectiveInfo(
        name="ORIGIN",
        category="Location Counter Control",
        description=(
            "Changes the current location counter value, i.e. the address from "
            "which the next statement is assembled."
        ),
        operand_policy=OPERAND_REQUIRED,
    ),
    "LTORG": DirectiveInfo(
        name="LTORG",
        category="Literal Pool Management",
        description=(
            "Flushes all currently pending literals into a literal pool placed "
            "at this point in the program."
        ),
        operand_policy=OPERAND_NONE,
    ),
}

# A modest educational set of common machine instructions, used only for
# statement classification (INSTRUCTION). It is intentionally not exhaustive.
KNOWN_INSTRUCTIONS = {
    "MOVER",
    "MOVEM",
    "ADD",
    "SUB",
    "MULT",
    "DIV",
    "BC",
    "READ",
    "PRINT",
    "COMP",
    "STOP",
}

# Common data declaration statements.
DATA_DIRECTIVES = {"DC", "DS"}

# Every operation the parser can name. Used to decide whether the first token
# of a line is an operation or a label.
KNOWN_OPERATIONS = frozenset(DIRECTIVES) | KNOWN_INSTRUCTIONS | DATA_DIRECTIVES
