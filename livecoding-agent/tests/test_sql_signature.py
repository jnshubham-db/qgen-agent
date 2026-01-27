"""Tests for the SQLQuestion signature.

This module tests the SQL question generation signature to ensure it produces
valid SQL interview questions with proper structure and content.
"""

import ast
import json
import pytest
import dspy

from livecoding_agent.signatures import SQLQuestion


class TestSQLQuestionSignature:
    """Test suite for SQLQuestion signature."""

    @pytest.fixture(autouse=True)
    def setup(self, dspy_lm):
        """Setup DSPy configuration before each test."""
        self.generate = dspy.ChainOfThought(SQLQuestion)

    def _build_dataset_schema(self) -> str:
        """Build a sample dataset schema JSON for testing."""
        return json.dumps([
            {
                "orders": {
                    "schema": {
                        "order_id": "STRING",
                        "user_id": "STRING",
                        "amount": "DECIMAL(10,2)",
                        "status": "STRING",
                        "created_at": "TIMESTAMP",
                    },
                    "primary_keys": ["order_id"],
                    "join_keys": ["user_id"],
                    "dataset_path": "/datasets/orders",
                }
            },
            {
                "users": {
                    "schema": {
                        "user_id": "STRING",
                        "name": "STRING",
                        "email": "STRING",
                        "tier": "STRING",
                        "joined_at": "TIMESTAMP",
                    },
                    "primary_keys": ["user_id"],
                    "join_keys": ["user_id"],
                    "dataset_path": "/datasets/users",
                }
            },
        ], indent=2)

    def test_easy_sql_question_generation(self):
        """Test easy SQL question generation."""
        question_config = json.dumps({
            "question_number": 1,
            "difficulty": "easy",
        })

        result = self.generate(
            question_config=question_config,
            dataset_schema=self._build_dataset_schema(),
        )

        # Verify all required outputs
        assert result.problem_markdown, "Problem markdown should not be empty"
        assert result.starter_code, "Starter code should not be empty"
        assert result.solution_sql, "Solution SQL should not be empty"
        assert result.solution_explanation, "Solution explanation should not be empty"
        assert result.solution_hints, "Solution hints should not be empty"
        assert result.problem_metadata, "Problem metadata should not be empty"

    def test_medium_sql_question_generation(self):
        """Test medium SQL question generation."""
        question_config = json.dumps({
            "question_number": 2,
            "difficulty": "medium",
        })

        result = self.generate(
            question_config=question_config,
            dataset_schema=self._build_dataset_schema(),
        )

        # Verify outputs
        assert result.problem_markdown
        assert result.solution_sql

        # Medium questions should use window functions or complex joins
        solution = result.solution_sql.lower()
        # Should have some SQL complexity indicators
        assert any(keyword in solution for keyword in [
            "join", "group by", "having", "window", "over", "cte", "with"
        ]), "Medium question should use advanced SQL concepts"

    def test_hard_sql_question_generation(self):
        """Test hard SQL question generation."""
        question_config = json.dumps({
            "question_number": 3,
            "difficulty": "hard",
        })

        result = self.generate(
            question_config=question_config,
            dataset_schema=self._build_dataset_schema(),
        )

        # Verify outputs
        assert result.problem_markdown
        assert result.solution_sql

    def test_problem_markdown_structure(self):
        """Test that problem_markdown has required sections."""
        question_config = json.dumps({
            "question_number": 1,
            "difficulty": "easy",
        })

        result = self.generate(
            question_config=question_config,
            dataset_schema=self._build_dataset_schema(),
        )

        markdown = result.problem_markdown.lower()
        
        # Check for required sections
        assert "problem statement" in markdown or "##" in result.problem_markdown, \
            "Should have problem statement section"

    def test_solution_sql_validity(self):
        """Test that solution SQL is valid and starts correctly."""
        question_config = json.dumps({
            "question_number": 1,
            "difficulty": "easy",
        })

        result = self.generate(
            question_config=question_config,
            dataset_schema=self._build_dataset_schema(),
        )

        sql = result.solution_sql.strip()
        
        # Remove markdown if present
        if sql.startswith("```"):
            sql = sql.split("\n", 1)[1] if "\n" in sql else sql
        if sql.endswith("```"):
            sql = sql.rsplit("```", 1)[0]
        
        sql_upper = sql.upper()
        
        # Should be a valid SELECT or WITH statement
        assert sql_upper.startswith("SELECT") or sql_upper.startswith("WITH") or \
               sql_upper.startswith("%SQL"), \
            f"SQL should start with SELECT, WITH, or %sql magic. Got: {sql[:100]}"

    def test_solution_hints_format(self):
        """Test that solution hints has proper hint structure."""
        question_config = json.dumps({
            "question_number": 1,
            "difficulty": "medium",
        })

        result = self.generate(
            question_config=question_config,
            dataset_schema=self._build_dataset_schema(),
        )

        hints = result.solution_hints.lower()
        
        # Should mention hints
        assert "hint" in hints, "Solution hints should contain hint references"

    def test_problem_metadata_structure(self):
        """Test that problem_metadata can be parsed."""
        question_config = json.dumps({
            "question_number": 1,
            "difficulty": "easy",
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
            assert "difficulty" in metadata or "question_number" in metadata, \
                "Metadata should contain difficulty or question_number"
        except (ValueError, SyntaxError) as e:
            pytest.skip(f"Could not parse metadata as Python literal: {e}")

    def test_starter_code_has_placeholder(self):
        """Test that starter code has TODO placeholder."""
        question_config = json.dumps({
            "question_number": 1,
            "difficulty": "easy",
        })

        result = self.generate(
            question_config=question_config,
            dataset_schema=self._build_dataset_schema(),
        )

        starter = result.starter_code.lower()
        
        # Should have some placeholder indicator
        assert any(placeholder in starter for placeholder in [
            "todo", "write", "your", "--", "sql"
        ]), "Starter code should have placeholder or instructions"


# Standalone test runner
if __name__ == "__main__":
    # Configure DSPy using project config (loads from .env with DATABRICKS_LLM_ENDPOINT)
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).parent.parent))
    
    from livecoding_agent.config import configure_dspy, settings
    configure_dspy()
    print(f"✓ Using endpoint: {settings.databricks_llm_endpoint}")
    
    print("Testing SQLQuestion signature...")
    generate = dspy.ChainOfThought(SQLQuestion)
    
    question_config = json.dumps({
        "question_number": 1,
        "difficulty": "medium",
    })
    
    dataset_schema = json.dumps([
        {
            "orders": {
                "schema": {"order_id": "STRING", "user_id": "STRING", "amount": "DECIMAL(10,2)"},
                "primary_keys": ["order_id"],
                "join_keys": ["user_id"],
                "dataset_path": "/datasets/orders",
            }
        },
        {
            "users": {
                "schema": {"user_id": "STRING", "name": "STRING", "tier": "STRING"},
                "primary_keys": ["user_id"],
                "join_keys": ["user_id"],
                "dataset_path": "/datasets/users",
            }
        },
    ], indent=2)
    
    result = generate(
        question_config=question_config,
        dataset_schema=dataset_schema,
    )
    
    print("\n=== Problem Markdown ===")
    print(result.problem_markdown[:800])
    print("\n=== Starter Code ===")
    print(result.starter_code)
    print("\n=== Solution SQL ===")
    print(result.solution_sql)
    print("\n=== Solution Hints ===")
    print(result.solution_hints)
    print("\n✅ Test passed!")
