"""Integration tests for DSPy signatures with real LLM calls.

These tests require a configured LLM endpoint and validate that
signatures produce valid structured output.

Run with: pytest tests/integration/ -v -m integration
"""

import json
import pytest

import dspy

pytestmark = pytest.mark.integration


class TestSQLQuestionSignatureIntegration:
    """Integration tests for SQLQuestion signature."""

    @pytest.fixture
    def sql_cot(self, dspy_configured):
        """Create ChainOfThought for SQL signature."""
        from livecoding_agent.signatures import SQLQuestion
        return dspy.ChainOfThought(SQLQuestion)

    def test_sql_signature_produces_structured_output(
        self, 
        sql_cot, 
        sample_dataset_schema_json,
        sample_question_config_easy,
        sample_previous_questions_empty,
    ):
        """Test SQL signature produces all required outputs."""
        result = sql_cot(
            question_config=sample_question_config_easy,
            dataset_schema=sample_dataset_schema_json,
            previous_questions_metadata=sample_previous_questions_empty,
        )
        
        # Check all required outputs are present
        assert hasattr(result, "problem_markdown")
        assert hasattr(result, "solution_sql")
        assert hasattr(result, "solution_hints")
        assert hasattr(result, "problem_metadata")
        assert hasattr(result, "question_metadata")
        
        # Check outputs are non-empty
        assert len(result.problem_markdown) > 0
        assert len(result.solution_sql) > 0

    def test_sql_signature_problem_metadata_is_parseable(
        self,
        sql_cot,
        sample_dataset_schema_json,
        sample_question_config_easy,
        sample_previous_questions_empty,
    ):
        """Test problem_metadata can be parsed."""
        result = sql_cot(
            question_config=sample_question_config_easy,
            dataset_schema=sample_dataset_schema_json,
            previous_questions_metadata=sample_previous_questions_empty,
        )
        
        # Try to parse the metadata
        metadata_str = result.problem_metadata
        # Clean markdown if present
        if "```" in metadata_str:
            metadata_str = metadata_str.replace("```python", "").replace("```json", "").replace("```", "")
        
        # Should be parseable as Python dict or JSON
        try:
            import ast
            metadata = ast.literal_eval(metadata_str.strip())
        except (ValueError, SyntaxError):
            try:
                metadata = json.loads(metadata_str.strip())
            except json.JSONDecodeError:
                pytest.fail(f"Could not parse problem_metadata: {metadata_str[:200]}")
        
        assert isinstance(metadata, dict)

    def test_sql_signature_question_metadata_is_valid_json(
        self,
        sql_cot,
        sample_dataset_schema_json,
        sample_question_config_easy,
        sample_previous_questions_empty,
    ):
        """Test question_metadata is valid JSON with required fields."""
        result = sql_cot(
            question_config=sample_question_config_easy,
            dataset_schema=sample_dataset_schema_json,
            previous_questions_metadata=sample_previous_questions_empty,
        )
        
        metadata_str = result.question_metadata
        if "```" in metadata_str:
            metadata_str = metadata_str.replace("```json", "").replace("```", "")
        
        metadata = json.loads(metadata_str.strip())
        
        # Check required fields
        assert "primary_concept" in metadata or "difficulty" in metadata

    def test_sql_solution_has_no_magic_command(
        self,
        sql_cot,
        sample_dataset_schema_json,
        sample_question_config_easy,
        sample_previous_questions_empty,
    ):
        """Test solution_sql does not contain %sql magic."""
        result = sql_cot(
            question_config=sample_question_config_easy,
            dataset_schema=sample_dataset_schema_json,
            previous_questions_metadata=sample_previous_questions_empty,
        )
        
        # Should not contain magic commands
        assert "%sql" not in result.solution_sql
        assert "# MAGIC" not in result.solution_sql


class TestPythonQuestionSignatureIntegration:
    """Integration tests for PythonQuestion signature."""

    @pytest.fixture
    def python_cot(self, dspy_configured):
        """Create ChainOfThought for Python signature."""
        from livecoding_agent.signatures import PythonQuestion
        return dspy.ChainOfThought(PythonQuestion)

    def test_python_signature_produces_structured_output(
        self,
        python_cot,
        sample_question_config_easy,
        sample_previous_questions_empty,
    ):
        """Test Python signature produces all required outputs."""
        result = python_cot(
            question_config=sample_question_config_easy,
            previous_questions_metadata=sample_previous_questions_empty,
        )
        
        # Check all required outputs are present
        assert hasattr(result, "problem_markdown")
        assert hasattr(result, "starter_code")
        assert hasattr(result, "solution_code")
        assert hasattr(result, "solution_hints")
        assert hasattr(result, "problem_metadata")
        assert hasattr(result, "question_metadata")

    def test_python_starter_code_has_function_signature(
        self,
        python_cot,
        sample_question_config_easy,
        sample_previous_questions_empty,
    ):
        """Test starter_code includes function signature."""
        result = python_cot(
            question_config=sample_question_config_easy,
            previous_questions_metadata=sample_previous_questions_empty,
        )
        
        # Starter code should have a function definition
        assert "def " in result.starter_code

    def test_python_solution_code_is_valid_python(
        self,
        python_cot,
        sample_question_config_easy,
        sample_previous_questions_empty,
    ):
        """Test solution_code is syntactically valid Python."""
        result = python_cot(
            question_config=sample_question_config_easy,
            previous_questions_metadata=sample_previous_questions_empty,
        )
        
        code = result.solution_code
        if "```" in code:
            code = code.replace("```python", "").replace("```", "")
        
        # Should compile without syntax errors
        compile(code.strip(), "<string>", "exec")


class TestSparkQuestionSignatureIntegration:
    """Integration tests for SparkQuestion signature."""

    @pytest.fixture
    def spark_cot(self, dspy_configured):
        """Create ChainOfThought for Spark signature."""
        from livecoding_agent.signatures import SparkQuestion
        return dspy.ChainOfThought(SparkQuestion)

    def test_spark_signature_produces_structured_output(
        self,
        spark_cot,
        sample_dataset_schema_json,
        sample_question_config_easy,
        sample_previous_questions_empty,
    ):
        """Test Spark signature produces all required outputs."""
        result = spark_cot(
            question_config=sample_question_config_easy,
            dataset_schema=sample_dataset_schema_json,
            previous_questions_metadata=sample_previous_questions_empty,
        )
        
        # Check all required outputs are present
        assert hasattr(result, "problem_markdown")
        assert hasattr(result, "inefficient_code")
        assert hasattr(result, "optimized_code")
        assert hasattr(result, "solution_hints")
        assert hasattr(result, "problem_metadata")
        assert hasattr(result, "question_metadata")

    def test_spark_code_uses_parameterized_paths(
        self,
        spark_cot,
        sample_dataset_schema_json,
        sample_question_config_easy,
        sample_previous_questions_empty,
    ):
        """Test Spark code uses f-string parameterized paths."""
        result = spark_cot(
            question_config=sample_question_config_easy,
            dataset_schema=sample_dataset_schema_json,
            previous_questions_metadata=sample_previous_questions_empty,
        )
        
        # Check for parameterized paths in both codes
        inefficient = result.inefficient_code
        optimized = result.optimized_code
        
        # At least one should use dataset_path variable
        combined = inefficient + optimized
        has_param_path = (
            "dataset_path" in combined or 
            "f\"" in combined or 
            "f'" in combined
        )
        assert has_param_path, "Spark code should use parameterized paths"

    def test_spark_problem_metadata_has_grading(
        self,
        spark_cot,
        sample_dataset_schema_json,
        sample_question_config_easy,
        sample_previous_questions_empty,
    ):
        """Test Spark problem_metadata includes grading criteria."""
        result = spark_cot(
            question_config=sample_question_config_easy,
            dataset_schema=sample_dataset_schema_json,
            previous_questions_metadata=sample_previous_questions_empty,
        )
        
        metadata_str = result.problem_metadata
        if "```" in metadata_str:
            metadata_str = metadata_str.replace("```python", "").replace("```json", "").replace("```", "")
        
        try:
            import ast
            metadata = ast.literal_eval(metadata_str.strip())
        except (ValueError, SyntaxError):
            metadata = json.loads(metadata_str.strip())
        
        # Should have grading or expected_optimizations
        assert "grading" in metadata or "expected_optimizations" in metadata


class TestUniquenessWithPreviousQuestions:
    """Test that previous_questions_metadata affects generation."""

    @pytest.fixture
    def sql_cot(self, dspy_configured):
        from livecoding_agent.signatures import SQLQuestion
        return dspy.ChainOfThought(SQLQuestion)

    def test_second_question_differs_from_first(
        self,
        sql_cot,
        sample_dataset_schema_json,
        sample_question_config_easy,
    ):
        """Test second question with metadata differs from first."""
        # Generate first question
        result1 = sql_cot(
            question_config=sample_question_config_easy,
            dataset_schema=sample_dataset_schema_json,
            previous_questions_metadata="[]",
        )
        
        # Extract metadata from first question
        first_metadata = result1.question_metadata
        if "```" in first_metadata:
            first_metadata = first_metadata.replace("```json", "").replace("```", "")
        
        previous_metadata = f"[{first_metadata}]"
        
        # Generate second question with previous metadata
        config2 = json.dumps({"question_number": 2, "difficulty": "easy"})
        result2 = sql_cot(
            question_config=config2,
            dataset_schema=sample_dataset_schema_json,
            previous_questions_metadata=previous_metadata,
        )
        
        # Questions should be different
        assert result1.solution_sql != result2.solution_sql
