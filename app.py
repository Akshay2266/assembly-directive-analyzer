"""Assembly Directive Analyzer — Streamlit user interface.

The UI is a thin layer over the analyzer package; all analysis logic lives in
``analyzer/`` so it can be reused from tests without launching the UI.
"""

from __future__ import annotations

import pathlib

import pandas as pd
import streamlit as st

from analyzer import AssemblyAnalyzer
from analyzer.analyzer import DIRECTIVE_ORDER
from analyzer.directives import DIRECTIVES as DIRECTIVE_METADATA
from analyzer.report import generate_csv, generate_text_report

APP_TITLE = "Assembly Directive Analyzer"
APP_SUBTITLE = "System Software — Assembler Directive Analysis"

# Derived from the single source of truth in analyzer/directives.py so the UI
# never duplicates directive metadata.
SUPPORTED = {name: DIRECTIVE_METADATA[name].category for name in DIRECTIVE_ORDER}


def load_samples() -> dict[str, str]:
    """Load the bundled ``samples/*.asm`` programs keyed by stem name."""
    samples_dir = pathlib.Path(__file__).resolve().parent / "samples"
    samples: dict[str, str] = {}
    if samples_dir.is_dir():
        for path in sorted(samples_dir.glob("*.asm")):
            samples[path.stem] = path.read_text(encoding="utf-8")
    return samples


SAMPLES = load_samples()


def render_results(result) -> None:
    """Render all result sections from an AnalysisResult object."""
    st.subheader("Analysis Results")

    # --- Overview ----------------------------------------------------------
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Lines", result.total_lines)
    col2.metric("Directives", result.directive_count)
    col3.metric("Symbols", len(result.symbol_table))
    col4.metric("Literals", len(result.literal_table))

    # --- Directive counts --------------------------------------------------
    st.subheader("Directive Counts")
    names = list(DIRECTIVE_ORDER)
    counts = [result.directive_counts.get(name, 0) for name in names]
    chart_df = pd.DataFrame({"Directive": names, "Count": counts}).set_index("Directive")
    st.bar_chart(chart_df)
    st.dataframe(
        pd.DataFrame({"Directive": names, "Count": counts}),
        width="stretch",
        hide_index=True,
    )

    # --- Line-by-line analysis ---------------------------------------------
    with st.expander("Line-by-Line Analysis", expanded=True):
        rows = [
            {
                "Line": lr.line_number,
                "Source": lr.original_text.strip(),
                "Label": lr.label if lr.label else "",
                "Operation": lr.operation if lr.operation else "",
                "Operands": lr.operands,
                "Type": lr.statement_type,
                "Directive": lr.directive if lr.directive else "",
                "Category": lr.category if lr.category else "",
                "Warning": lr.warning if lr.warning else "",
            }
            for lr in result.line_results
        ]
        st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)

    # --- Symbol table ------------------------------------------------------
    st.subheader("Symbol Table (SYMTAB)")
    if result.symbol_table:
        symbol_rows = [
            {
                "Symbol": entry.symbol,
                "Value": entry.value,
                "Line": entry.line,
                "Definition": entry.definition_type,
            }
            for entry in result.symbol_table
        ]
        st.dataframe(pd.DataFrame(symbol_rows), width="stretch", hide_index=True)
    else:
        st.info("No symbols defined — no EQU directives found.")

    # --- Literal table / pools ---------------------------------------------
    st.subheader("Literal Table / Pools")
    if result.literal_table:
        literal_rows = [
            {
                "Literal": entry.literal,
                "Line": entry.line,
                "Pool": entry.pool if entry.pool is not None else "",
                "Status": entry.status,
            }
            for entry in result.literal_table
        ]
        st.dataframe(pd.DataFrame(literal_rows), width="stretch", hide_index=True)
    else:
        st.info("No literals detected.")

    if result.literal_pools:
        for pool in result.literal_pools:
            literals_text = ", ".join(l.literal for l in pool.literals)
            st.markdown(
                f"**Literal Pool #{pool.number}** — "
                f"{pool.origin_statement} (line {pool.origin_line}): `{literals_text}`"
            )

    # --- Warnings ----------------------------------------------------------
    st.subheader("Warnings")
    if result.warnings:
        for warning in result.warnings:
            st.warning(warning)
    else:
        st.success("No warnings.")

    # --- Downloads ---------------------------------------------------------
    st.subheader("Report Downloads")
    csv_data = generate_csv(result)
    report_data = generate_text_report(result)
    col_a, col_b = st.columns(2)
    col_a.download_button(
        "Download CSV",
        data=csv_data,
        file_name="assembly_analysis.csv",
        mime="text/csv",
    )
    col_b.download_button(
        "Download Text Report",
        data=report_data,
        file_name="assembly_analysis_report.txt",
        mime="text/plain",
    )


def main() -> None:
    st.set_page_config(page_title=APP_TITLE, layout="wide")
    st.title(APP_TITLE)
    st.caption(APP_SUBTITLE)

    # --- Sidebar -----------------------------------------------------------
    with st.sidebar:
        st.header("About")
        st.markdown(
            "This tool analyzes an assembly language program and detects, "
            "classifies, and reports on assembler directives — "
            "demonstrating the directive-handling stage of an assembler."
        )
        st.markdown(
            "It is an **Assembly Directive Analyzer** for System Software "
            "(GTU BE05000261), not a complete assembler."
        )

        st.header("Supported Directives")
        for name, category in SUPPORTED.items():
            st.markdown(f"**{name}** — {category}")

        st.header("Sample Program")
        sample_names = ["-- Select a sample --"] + list(SAMPLES.keys())
        selected = st.selectbox("Load sample", sample_names, key="sample_selector")
        if selected != "-- Select a sample --":
            # Only load the sample when the selection actually changes; otherwise
            # the rerun triggered by Analyze would overwrite manual edits.
            if st.session_state.get("loaded_sample") != selected:
                st.session_state["source_input"] = SAMPLES[selected]
                st.session_state["loaded_sample"] = selected

        if st.button("Reset editor", width="stretch"):
            st.session_state["source_input"] = ""
            st.session_state.pop("result", None)

    # --- Input -------------------------------------------------------------
    st.header("Input Assembly Program")
    st.caption("Upload an assembly source file, paste code below, or load a sample from the sidebar.")

    uploaded = st.file_uploader(
        "Upload an assembly source file (.asm / .txt)", type=["asm", "txt"]
    )
    if uploaded is not None:
        if st.session_state.get("last_upload_name") != uploaded.name:
            content = uploaded.getvalue().decode("utf-8", errors="replace")
            st.session_state["source_input"] = content
            st.session_state["last_upload_name"] = uploaded.name
        st.success(f"Uploaded: {uploaded.name}")

    if "source_input" not in st.session_state:
        st.session_state["source_input"] = ""

    source = st.text_area(
        "Assembly source code",
        key="source_input",
        height=320,
        placeholder="START 100\n\nMOVER AREG, VALUE\nVALUE EQU 50\n\nEND",
    )

    # Invalidate stale results as soon as the source changes.
    stored_result = st.session_state.get("result")
    if stored_result is not None and stored_result.source != source:
        stored_result = None
        st.session_state["result"] = None

    analyze_clicked = st.button("Analyze Program", type="primary")

    # --- Analysis ----------------------------------------------------------
    result = None
    if analyze_clicked:
        if not source.strip():
            st.warning("Please provide an assembly program.")
        else:
            try:
                result = AssemblyAnalyzer().analyze(source)
                st.session_state["result"] = result
            except Exception as exc:  # noqa: BLE001 - keep the UI alive
                st.error(f"Analysis failed unexpectedly: {exc}")
                st.session_state["result"] = None
    else:
        result = stored_result

    if result is not None:
        render_results(result)

    st.divider()
    st.caption("Academic project — Assembly Directive Analyzer (System Software).")


if __name__ == "__main__":
    main()
