"""DSPy signatures for evaluation."""

from .sql import SQLEvaluationSignature
from .python import PythonEvaluationSignature
from .spark import SparkEvaluationSignature
from .scala import ScalaEvaluationSignature
from .judge import JudgeSignature
from .summary import SummarySignature

__all__ = [
    "SQLEvaluationSignature",
    "PythonEvaluationSignature",
    "SparkEvaluationSignature",
    "ScalaEvaluationSignature",
    "JudgeSignature",
    "SummarySignature",
]
