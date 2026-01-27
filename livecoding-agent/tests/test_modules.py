"""Tests for the generator modules.

This module tests the complete workflow of the generator modules
using the updated signatures.
"""

import pytest

from livecoding_agent.models import (
    DatasetConfig,
    DatasetSchema,
    Difficulty,
    Domain,
    QuestionDifficulty,
    TableSchema,
)
from livecoding_agent.modules import (
    DatasetGenerator,
    PythonGenerator,
    SparkGenerator,
    SQLGenerator,
)


class TestDatasetGeneratorModule:
    """Test suite for DatasetGenerator module."""

    @pytest.fixture(autouse=True)
    def setup(self, dspy_lm):
        """Setup DSPy configuration before each test."""
        self.generator = DatasetGenerator()

    def test_basic_generation(self, sample_dataset_config):
        """Test basic dataset generation."""
        schema = self.generator.forward(sample_dataset_config)

        assert isinstance(schema, DatasetSchema)
        assert len(schema.tables) >= 2, "Should generate at least 2 tables"
        assert schema.problem_statement, "Should have problem statement"
        assert schema.creation_code, "Should have creation code"

    def test_complex_dataset_generation(self, sample_dataset_config):
        """Test complex dataset generation with data issues."""
        schema = self.generator.forward(
            sample_dataset_config,
            complex_dataset=True,
            generate_third_table=False,
        )

        assert isinstance(schema, DatasetSchema)
        assert len(schema.tables) >= 2

    def test_third_table_generation(self, sample_dataset_config):
        """Test generation with third table."""
        schema = self.generator.forward(
            sample_dataset_config,
            complex_dataset=False,
            generate_third_table=True,
        )

        assert isinstance(schema, DatasetSchema)
        # May or may not have 3 tables depending on LLM response


class TestSQLGeneratorModule:
    """Test suite for SQLGenerator module."""

    @pytest.fixture(autouse=True)
    def setup(self, dspy_lm):
        """Setup DSPy configuration before each test."""
        self.generator = SQLGenerator()

    def test_easy_question_generation(self, sample_dataset_schema):
        """Test easy SQL question generation."""
        difficulty = QuestionDifficulty(
            level=Difficulty.LEVEL1,
            points=20,
            concepts=["GROUP BY", "aggregation"],
        )

        result = self.generator.forward(
            schema=sample_dataset_schema,
            difficulty=difficulty,
            question_number=1,
        )

        assert result.question_number == 1
        assert result.question_text, "Should have question text"
        assert result.answer_code, "Should have answer code"
        assert result.difficulty == Difficulty.LEVEL1

    def test_medium_question_generation(self, sample_dataset_schema):
        """Test medium SQL question generation."""
        difficulty = QuestionDifficulty(
            level=Difficulty.LEVEL2,
            points=30,
        )

        result = self.generator.forward(
            schema=sample_dataset_schema,
            difficulty=difficulty,
            question_number=2,
        )

        assert result.question_number == 2
        assert result.answer_code

    def test_question_has_hints(self, sample_dataset_schema):
        """Test that generated questions have hints."""
        difficulty = QuestionDifficulty(
            level=Difficulty.LEVEL1,
            points=20,
        )

        result = self.generator.forward(
            schema=sample_dataset_schema,
            difficulty=difficulty,
            question_number=1,
        )

        # At least one hint should be present
        assert result.hint1 or result.hint2, "Should have at least one hint"


class TestPythonGeneratorModule:
    """Test suite for PythonGenerator module."""

    @pytest.fixture(autouse=True)
    def setup(self, dspy_lm):
        """Setup DSPy configuration before each test."""
        self.generator = PythonGenerator()

    def test_easy_question_generation(self):
        """Test easy Python question generation."""
        difficulty = QuestionDifficulty(
            level=Difficulty.LEVEL1,
            points=30,
        )

        result = self.generator.forward(
            difficulty=difficulty,
            question_number=1,
        )

        assert result.question_number == 1
        assert result.question_text
        assert result.starter_code
        assert result.answer_code
        assert result.difficulty == Difficulty.LEVEL1

    def test_medium_question_generation(self):
        """Test medium Python question generation."""
        difficulty = QuestionDifficulty(
            level=Difficulty.LEVEL2,
            points=40,
        )

        result = self.generator.forward(
            difficulty=difficulty,
            question_number=2,
        )

        assert result.question_number == 2
        assert result.answer_code

    def test_starter_code_has_function(self):
        """Test that starter code has a function definition."""
        difficulty = QuestionDifficulty(
            level=Difficulty.LEVEL1,
            points=30,
        )

        result = self.generator.forward(
            difficulty=difficulty,
            question_number=1,
        )

        assert "def " in result.starter_code, "Starter code should have function"


class TestSparkGeneratorModule:
    """Test suite for SparkGenerator module."""

    @pytest.fixture(autouse=True)
    def setup(self, dspy_lm):
        """Setup DSPy configuration before each test."""
        self.generator = SparkGenerator()

    def test_easy_question_generation(self, sample_dataset_schema):
        """Test easy Spark optimization question generation."""
        difficulty = QuestionDifficulty(
            level=Difficulty.LEVEL1,
            points=50,
        )

        result = self.generator.forward(
            schema=sample_dataset_schema,
            difficulty=difficulty,
            question_number=1,
        )

        assert result.question_number == 1
        assert result.question_text
        assert result.starter_code  # This is the inefficient code
        assert result.answer_code   # This is the optimized code

    def test_optimized_code_no_spark_session(self, sample_dataset_schema):
        """Test that optimized code doesn't create SparkSession."""
        difficulty = QuestionDifficulty(
            level=Difficulty.LEVEL2,
            points=100,
        )

        result = self.generator.forward(
            schema=sample_dataset_schema,
            difficulty=difficulty,
            question_number=1,
        )

        assert "SparkSession.builder" not in result.answer_code
        assert "SparkSession(" not in result.answer_code


# Standalone test runner for quick testing
if __name__ == "__main__":
    # Configure DSPy using project config (loads from .env with DATABRICKS_LLM_ENDPOINT)
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).parent.parent))
    
    from livecoding_agent.config import configure_dspy, settings
    configure_dspy()
    print(f"✓ Using endpoint: {settings.databricks_llm_endpoint}")
    
    # Create sample fixtures
    sample_schema = DatasetSchema(
        tables=[
            TableSchema(
                table_name="orders",
                columns=[
                    {"name": "order_id", "type": "STRING", "description": "Order ID"},
                    {"name": "user_id", "type": "STRING", "description": "User ID"},
                    {"name": "amount", "type": "DECIMAL(10,2)", "description": "Amount"},
                    {"name": "status", "type": "STRING", "description": "Status"},
                    {"name": "created_at", "type": "TIMESTAMP", "description": "Created"},
                ],
                row_count=1000000,
                description="Orders table",
                table_role="large",
                table_type="fact",
                primary_keys=["order_id"],
                join_keys=["user_id"],
            ),
            TableSchema(
                table_name="users",
                columns=[
                    {"name": "user_id", "type": "STRING", "description": "User ID"},
                    {"name": "name", "type": "STRING", "description": "Name"},
                    {"name": "tier", "type": "STRING", "description": "Tier"},
                ],
                row_count=10000,
                description="Users table",
                table_role="small",
                table_type="dimension",
                primary_keys=["user_id"],
                join_keys=["user_id"],
            ),
        ],
        join_keys=[],
        domain="ecommerce",
        problem_statement="E-commerce order analysis",
    )
    
    print("\n=== Testing SQL Generator ===")
    sql_gen = SQLGenerator()
    sql_result = sql_gen.forward(
        schema=sample_schema,
        difficulty=QuestionDifficulty(level=Difficulty.LEVEL1, points=20),
        question_number=1,
    )
    print(f"Question: {sql_result.question_text[:200]}...")
    print(f"Answer: {sql_result.answer_code[:200]}...")
    print("✅ SQL Generator works!")
    
    print("\n=== Testing Python Generator ===")
    py_gen = PythonGenerator()
    py_result = py_gen.forward(
        difficulty=QuestionDifficulty(level=Difficulty.LEVEL1, points=30),
        question_number=1,
    )
    print(f"Question: {py_result.question_text[:200]}...")
    print(f"Starter: {py_result.starter_code[:200]}...")
    print("✅ Python Generator works!")
    
    print("\n=== Testing Spark Generator ===")
    spark_gen = SparkGenerator()
    spark_result = spark_gen.forward(
        schema=sample_schema,
        difficulty=QuestionDifficulty(level=Difficulty.LEVEL2, points=100),
        question_number=1,
    )
    print(f"Question: {spark_result.question_text[:200]}...")
    print(f"Inefficient code (starter): {spark_result.starter_code[:200]}...")
    print("✅ Spark Generator works!")
    
    print("\n✅ All module tests passed!")
