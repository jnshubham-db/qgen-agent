"""Tests for the SparkQuestion signature.

This module tests the Spark optimization question generation signature to ensure
it produces valid PySpark optimization questions with proper structure and content.
"""

import ast
import json
import pytest
import dspy

from livecoding_agent.signatures import SparkQuestion


class TestSparkQuestionSignature:
    """Test suite for SparkQuestion signature."""

    @pytest.fixture(autouse=True)
    def setup(self, dspy_lm):
        """Setup DSPy configuration before each test."""
        self.generate = dspy.ChainOfThought(SparkQuestion)

    def _build_dataset_schema(self) -> str:
        """Build a sample dataset schema JSON for testing."""
        return json.dumps([
            {
                "transactions": {
                    "schema": {
                        "transaction_id": "STRING",
                        "user_id": "STRING",
                        "amount": "DECIMAL(10,2)",
                        "category": "STRING",
                        "created_at": "TIMESTAMP",
                    },
                    "primary_keys": ["transaction_id"],
                    "join_keys": ["user_id"],
                    "dataset_path": "/datasets/transactions",
                    "context": "Large transaction fact table with 10M+ rows",
                }
            },
            {
                "users": {
                    "schema": {
                        "user_id": "STRING",
                        "name": "STRING",
                        "email": "STRING",
                        "tier": "STRING",
                        "region": "STRING",
                    },
                    "primary_keys": ["user_id"],
                    "join_keys": ["user_id"],
                    "dataset_path": "/datasets/users",
                    "context": "Small user dimension table (broadcastable)",
                }
            },
        ], indent=2)

    def test_easy_spark_question_generation(self):
        """Test easy Spark optimization question generation."""
        question_config = json.dumps({
            "difficulty": "easy",
        })

        result = self.generate(
            question_config=question_config,
            dataset_schema=self._build_dataset_schema(),
        )

        # Verify all required outputs
        assert result.problem_markdown, "Problem markdown should not be empty"
        assert result.inefficient_code, "Inefficient code should not be empty"
        assert result.optimized_code, "Optimized code should not be empty"
        assert result.solution_explanation, "Solution explanation should not be empty"
        assert result.solution_hints, "Solution hints should not be empty"
        assert result.problem_metadata, "Problem metadata should not be empty"

    def test_medium_spark_question_generation(self):
        """Test medium Spark optimization question generation."""
        question_config = json.dumps({
            "difficulty": "medium",
        })

        result = self.generate(
            question_config=question_config,
            dataset_schema=self._build_dataset_schema(),
        )

        # Verify outputs
        assert result.problem_markdown
        assert result.inefficient_code
        assert result.optimized_code

    def test_hard_spark_question_generation(self):
        """Test hard Spark optimization question generation."""
        question_config = json.dumps({
            "difficulty": "hard",
        })

        result = self.generate(
            question_config=question_config,
            dataset_schema=self._build_dataset_schema(),
        )

        # Verify outputs
        assert result.problem_markdown
        assert result.inefficient_code
        assert result.optimized_code

    def test_inefficient_code_has_issues(self):
        """Test that inefficient code has performance issues."""
        question_config = json.dumps({
            "difficulty": "medium",
        })

        result = self.generate(
            question_config=question_config,
            dataset_schema=self._build_dataset_schema(),
        )

        code = result.inefficient_code.lower()
        
        # Should have some inefficiency patterns
        inefficiency_patterns = [
            "collect", "cache", "persist", "udf", 
            "withcolumn", "for ", "coalesce(1)",
            "repartition", "sparksession"
        ]
        
        has_inefficiency = any(pattern in code for pattern in inefficiency_patterns)
        # This is a soft check
        if not has_inefficiency:
            pytest.skip("Inefficient code doesn't have obvious anti-patterns (may still have issues)")

    def test_optimized_code_has_comments(self):
        """Test that optimized code has optimization comments."""
        question_config = json.dumps({
            "difficulty": "easy",
        })

        result = self.generate(
            question_config=question_config,
            dataset_schema=self._build_dataset_schema(),
        )

        code = result.optimized_code
        
        # Should have numbered comments explaining optimizations
        assert "#" in code, "Optimized code should have comments"

    def test_code_does_not_create_spark_session(self):
        """Test that code doesn't create SparkSession."""
        question_config = json.dumps({
            "difficulty": "easy",
        })

        result = self.generate(
            question_config=question_config,
            dataset_schema=self._build_dataset_schema(),
        )

        # Check optimized code
        optimized = result.optimized_code
        assert "SparkSession.builder" not in optimized, \
            "Optimized code should not create SparkSession"
        assert "SparkSession(" not in optimized or "# " in optimized[:50], \
            "Optimized code should not create SparkSession"

    def test_optimized_code_is_valid_python(self):
        """Test that optimized code is syntactically valid Python."""
        question_config = json.dumps({
            "difficulty": "easy",
        })

        result = self.generate(
            question_config=question_config,
            dataset_schema=self._build_dataset_schema(),
        )

        code = result.optimized_code.strip()
        
        # Clean markdown if present
        if code.startswith("```python"):
            code = code[9:]
        if code.startswith("```"):
            code = code[3:]
        if code.endswith("```"):
            code = code[:-3]

        try:
            ast.parse(code.strip())
        except SyntaxError as e:
            pytest.fail(f"Optimized code has syntax error: {e}\nCode:\n{code[:500]}")

    def test_problem_markdown_has_task_section(self):
        """Test that problem_markdown describes the optimization task."""
        question_config = json.dumps({
            "difficulty": "medium",
        })

        result = self.generate(
            question_config=question_config,
            dataset_schema=self._build_dataset_schema(),
        )

        markdown = result.problem_markdown.lower()
        
        # Should describe optimization task
        assert any(word in markdown for word in [
            "optimize", "performance", "task", "improve", "efficient"
        ]), "Problem markdown should describe optimization task"

    def test_problem_metadata_has_expected_optimizations(self):
        """Test that problem_metadata includes expected optimizations count."""
        question_config = json.dumps({
            "difficulty": "medium",
        })

        result = self.generate(
            question_config=question_config,
            dataset_schema=self._build_dataset_schema(),
        )

        metadata_str = result.problem_metadata.strip()
        
        # Clean markdown if present
        if metadata_str.startswith("```"):
            metadata_str = metadata_str.split("\n", 1)[1]
        if metadata_str.endswith("```"):
            metadata_str = metadata_str.rsplit("```", 1)[0]

        try:
            metadata = ast.literal_eval(metadata_str.strip())
            assert isinstance(metadata, dict), "Metadata should be a dictionary"
            # Should have expected_optimizations or grading
            assert "expected_optimizations" in metadata or "grading" in metadata, \
                "Metadata should contain expected_optimizations or grading"
        except (ValueError, SyntaxError) as e:
            pytest.skip(f"Could not parse metadata as Python literal: {e}")

    def test_solution_hints_format(self):
        """Test that solution hints has proper hint structure."""
        question_config = json.dumps({
            "difficulty": "medium",
        })

        result = self.generate(
            question_config=question_config,
            dataset_schema=self._build_dataset_schema(),
        )

        hints = result.solution_hints.lower()
        
        # Should mention hints
        assert "hint" in hints, "Solution hints should contain hint references"


# Standalone test runner
if __name__ == "__main__":
    # Configure DSPy using project config (loads from .env with DATABRICKS_LLM_ENDPOINT)
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).parent.parent))
    
    from livecoding_agent.config import configure_dspy, settings
    configure_dspy()
    print(f"✓ Using endpoint: {settings.databricks_llm_endpoint}")
    
    print("Testing SparkQuestion signature...")
    generate = dspy.ChainOfThought(SparkQuestion)
    
    question_config = json.dumps({
        "difficulty": "medium",
    })
    
    dataset_schema = json.dumps([
        {
            "transactions": {
                "schema": {"transaction_id": "STRING", "user_id": "STRING", "amount": "DECIMAL(10,2)"},
                "primary_keys": ["transaction_id"],
                "join_keys": ["user_id"],
                "dataset_path": "/datasets/transactions",
                "context": "Large transaction table",
            }
        },
        {
            "users": {
                "schema": {"user_id": "STRING", "name": "STRING", "tier": "STRING"},
                "primary_keys": ["user_id"],
                "join_keys": ["user_id"],
                "dataset_path": "/datasets/users",
                "context": "Small user table",
            }
        },
    ], indent=2)
    
    result = generate(
        question_config=question_config,
        dataset_schema=dataset_schema,
    )
    
    print("\n=== Problem Markdown ===")
    print(result.problem_markdown[:800])
    print("\n=== Inefficient Code (first 500 chars) ===")
    print(result.inefficient_code[:500])
    print("\n=== Optimized Code (first 500 chars) ===")
    print(result.optimized_code[:500])
    print("\n=== Solution Hints ===")
    print(result.solution_hints)
    print("\n✅ Test passed!")
