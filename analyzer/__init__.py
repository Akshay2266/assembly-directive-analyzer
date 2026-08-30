"""Assembly Directive Analyzer — core analysis package.

The package is independent of the Streamlit UI so it can be used from scripts
and automated tests::

    from analyzer import AssemblyAnalyzer
    result = AssemblyAnalyzer().analyze(source_code)
"""

from .analyzer import AnalysisResult, AssemblyAnalyzer
from .parser import LineResult

__all__ = ["AssemblyAnalyzer", "AnalysisResult", "LineResult"]
