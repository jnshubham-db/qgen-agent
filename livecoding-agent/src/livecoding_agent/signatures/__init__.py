"""DSPy Signatures for the Live Coding Agent."""

from .code_fix import DatasetCodeFix, PythonCodeFix, SparkCodeFix, SQLCodeFix
from .dataset import ComplexDatasetSpec
from .python import PythonQuestion
from .spark import SparkQuestion
from .sql import SQLQuestion

__all__ = [
    # Dataset generation
    "ComplexDatasetSpec",
    # Combined question+answer signatures
    "SQLQuestion",
    "PythonQuestion",
    "SparkQuestion",
    # Code fix signatures
    "SQLCodeFix",
    "PythonCodeFix",
    "SparkCodeFix",
    "DatasetCodeFix",
]
