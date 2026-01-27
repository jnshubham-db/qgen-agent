"""DSPy Modules for LLM-based code fixing."""

from typing import Optional

import dspy

from ..models import DatasetSchema
from ..signatures.code_fix import PythonCodeFix, SparkCodeFix, SQLCodeFix


class SQLCodeFixer(dspy.Module):
    """Fix SQL code using LLM based on validation errors.

    Takes failed SQL code and error messages, returns corrected code.
    """

    def __init__(self) -> None:
        super().__init__()
        self.fix = dspy.ChainOfThought(SQLCodeFix)

    def forward(
        self,
        code: str,
        error_message: str,
        question_text: str,
        schema: Optional[DatasetSchema] = None,
        suggestions: str = "",
    ) -> tuple[str, str]:
        """Fix SQL code based on validation errors.

        Args:
            code: The SQL code that failed validation
            error_message: The error message from validation
            question_text: The original question
            schema: Optional dataset schema for context
            suggestions: Optional suggestions for fixing

        Returns:
            Tuple of (fixed_code, fix_explanation)
        """
        result = self.fix(
            original_code=code,
            error_message=error_message,
            question_text=question_text,
            dataset_schema=schema.format_for_llm() if schema else "Schema not provided",
            suggestions=suggestions,
        )

        # ChainOfThought adds 'reasoning' field, use it as explanation
        explanation = getattr(result, 'reasoning', '') or "Code fixed based on error analysis"
        return result.fixed_code, explanation


class PythonCodeFixer(dspy.Module):
    """Fix Python code using LLM based on validation errors.

    Takes failed Python code and error messages, returns corrected code.
    """

    def __init__(self) -> None:
        super().__init__()
        self.fix = dspy.ChainOfThought(PythonCodeFix)

    def forward(
        self,
        code: str,
        error_message: str,
        question_text: str,
        suggestions: str = "",
    ) -> tuple[str, str]:
        """Fix Python code based on validation errors.

        Args:
            code: The Python code that failed validation
            error_message: The error message from validation
            question_text: The original question
            suggestions: Optional suggestions for fixing

        Returns:
            Tuple of (fixed_code, fix_explanation)
        """
        result = self.fix(
            original_code=code,
            error_message=error_message,
            question_text=question_text,
            suggestions=suggestions,
        )

        # ChainOfThought adds 'reasoning' field, use it as explanation
        explanation = getattr(result, 'reasoning', '') or "Code fixed based on error analysis"
        return result.fixed_code, explanation


class SparkCodeFixer(dspy.Module):
    """Fix PySpark code using LLM based on validation errors.

    Takes failed Spark code and error messages, returns corrected code.
    """

    def __init__(self) -> None:
        super().__init__()
        self.fix = dspy.ChainOfThought(SparkCodeFix)

    def forward(
        self,
        code: str,
        error_message: str,
        question_text: str,
        schema: Optional[DatasetSchema] = None,
        suggestions: str = "",
    ) -> tuple[str, str]:
        """Fix Spark code based on validation errors.

        Args:
            code: The Spark code that failed validation
            error_message: The error message from validation
            question_text: The original question
            schema: Optional dataset schema for context
            suggestions: Optional suggestions for fixing

        Returns:
            Tuple of (fixed_code, fix_explanation)
        """
        result = self.fix(
            original_code=code,
            error_message=error_message,
            question_text=question_text,
            dataset_schema=schema.format_for_llm() if schema else "Schema not provided",
            suggestions=suggestions,
        )

        # ChainOfThought adds 'reasoning' field, use it as explanation
        explanation = getattr(result, 'reasoning', '') or "Code fixed based on error analysis"
        return result.fixed_code, explanation
