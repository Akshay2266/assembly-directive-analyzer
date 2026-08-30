# Assembly Directive Analyzer

An academic **System Software** project (GTU BE05000261) that reads an assembly
language program, detects and classifies assembler directives, builds a symbol
table, tracks literals / literal pools, and produces a downloadable analysis
report and CSV.

## Overview

The application follows the classic flow of the directive-handling stage of an
assembler:

```
Assembly source program
        ↓
Line-by-line parsing (labels, operations, operands, comments)
        ↓
Directive detection  (START, END, EQU, ORIGIN, LTORG)
        ↓
Directive classification
        ↓
Symbol table generation  (EQU)
Literal analysis          (LTORG / literal pools)
        ↓
Result aggregation
        ↓
Report + CSV generation
```

The core analysis engine lives in the `analyzer/` package and is fully
independent of the Streamlit UI, so it can also be driven from Python or tests.

## Features

- Line-by-line parsing of assembly source (labels, mnemonics, operands)
- Case-insensitive detection of the five supported directives
- Comment (`;`) and blank-line handling
- Directive classification with category and description
- Basic symbol table built from `EQU` definitions (duplicate detection)
- Literal detection (`='5'`, `=10`) and `LTORG` literal pools
- Statement classification: directive / instruction / data / comment / blank / unknown
- Validation warnings (missing operands, unknown operations, missing START/END)
- Downloadable CSV and plain-text analysis report
- Sample assembly programs for quick demonstration
- Streamlit web UI: paste code, upload `.asm`/`.txt`, or load a sample

## Supported Directives

| Directive | Category |
|-----------|----------|
| `START`   | Program Initialization |
| `END`     | Program Termination |
| `EQU`     | Symbol Definition |
| `ORIGIN`  | Location Counter Control |
| `LTORG`   | Literal Pool Management |

## Technology

- Python 3.10+
- Streamlit
- Pandas (used for result tables / charts in the UI)
- Pytest
- Standard library for parsing, symbols, literals, and report generation

## Project Structure

```
assembly-directive-analyzer/
│
├── app.py                 # Streamlit user interface
├── analyzer/              # Core analysis engine (UI-independent)
│   ├── __init__.py
│   ├── directives.py      # Directive metadata & known operations
│   ├── parser.py          # Line-by-line source parsing
│   ├── analyzer.py        # Orchestrator + AnalysisResult model
│   ├── symbols.py         # Symbol table (EQU)
│   ├── literals.py        # Literal detection + LTORG pools
│   └── report.py          # Text report + CSV generation
├── samples/               # Sample assembly programs (.asm)
├── tests/                 # pytest test suite
├── requirements.txt
├── README.md
└── LICENSE
```

## Installation

Windows instructions:

```powershell
python -m venv .venv
```

Activate the environment.

PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

CMD:

```bat
.venv\Scripts\activate
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

## Running

```powershell
streamlit run app.py
```

A browser window opens at `http://localhost:8501`.

## Testing

```powershell
pytest
```

## Example

Paste the following into the editor and click **Analyze Program**:

```asm
START 100

VALUE EQU 50

LOOP MOVER AREG, VALUE
     ADD AREG, ='5'

ORIGIN 500
LTORG
END
```

The tool reports `START`, `EQU`, `ORIGIN`, `LTORG`, `END`, shows the symbol
`VALUE -> 50`, the literal `='5'` assigned to a literal pool, and a
line-by-line analysis you can download as CSV or a text report.

## Scope

This is an **academic assembler directive analyzer** for the System Software
course. It detects and classifies the five supported directives and related
constructs for learning purposes — it is **not** a complete assembler
(no machine-code / object-code generation, no full symbol resolution, no
linker). It is intended to demonstrate assembler design concepts practically.
