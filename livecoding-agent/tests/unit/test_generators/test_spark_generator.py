"""Unit tests for SparkGenerator helper methods.

Tests the parsing, cleaning, and formatting methods without LLM calls.
"""

import json
import pytest

from livecoding_agent.modules import SparkGenerator
from livecoding_agent.models import DatasetSchema, TableSchema


class TestSparkGeneratorSchemaConversion:
    """Test _schema_to_json conversion method."""

    @pytest.fixture
    def generator(self):
        return SparkGenerator()

    @pytest.fixture
    def sample_schema(self):
        """Sample DatasetSchema for testing."""
        return DatasetSchema(
            tables=[
                TableSchema(
                    table_name="transactions",
                    columns=[
                        {"name": "txn_id", "type": "STRING", "description": "Transaction ID"},
                        {"name": "amount", "type": "DECIMAL(10,2)", "description": "Amount"},
                    ],
                    row_count=10000000,
                    description="Large transactions table",
                    primary_keys=["txn_id"],
                    join_keys=["user_id"],
                ),
                TableSchema(
                    table_name="users",
                    columns=[
                        {"name": "user_id", "type": "STRING", "description": "User ID"},
                    ],
                    row_count=50000,
                    description="Small users table",
                    primary_keys=["user_id"],
                    join_keys=["user_id"],
                ),
            ],
            domain="fintech",
            problem_statement="Financial analytics",
        )

    def test_schema_to_json_returns_valid_json(self, generator, sample_schema):
        """Test _schema_to_json returns valid JSON string."""
        result = generator._schema_to_json(sample_schema)
        
        parsed = json.loads(result)
        assert isinstance(parsed, list)
        assert len(parsed) == 2

    def test_schema_to_json_includes_context(self, generator, sample_schema):
        """Test schema includes context field."""
        result = generator._schema_to_json(sample_schema)
        parsed = json.loads(result)
        
        # Find transactions table
        txn_table = next((item["transactions"] for item in parsed if "transactions" in item), None)
        assert txn_table is not None
        assert "context" in txn_table

    def test_schema_to_json_includes_dataset_path(self, generator, sample_schema):
        """Test schema includes dataset_path."""
        result = generator._schema_to_json(sample_schema)
        parsed = json.loads(result)
        
        txn_table = next((item["transactions"] for item in parsed if "transactions" in item), None)
        assert "dataset_path" in txn_table


class TestSparkGeneratorQuestionConfig:
    """Test _build_question_config method."""

    @pytest.fixture
    def generator(self):
        return SparkGenerator()

    def test_build_question_config_returns_json(self, generator):
        """Test _build_question_config returns valid JSON."""
        from livecoding_agent.models import QuestionDifficulty, Difficulty
        
        difficulty = QuestionDifficulty(level=Difficulty.LEVEL2, points=100)
        result = generator._build_question_config(difficulty)
        
        parsed = json.loads(result)
        assert isinstance(parsed, dict)

    def test_build_question_config_contains_difficulty(self, generator):
        """Test config contains difficulty field."""
        from livecoding_agent.models import QuestionDifficulty, Difficulty
        
        difficulty = QuestionDifficulty(level=Difficulty.LEVEL3, points=100)
        result = generator._build_question_config(difficulty)
        
        parsed = json.loads(result)
        assert parsed["difficulty"] == "hard"


class TestSparkGeneratorCodeCleaning:
    """Test _clean_spark_code method."""

    @pytest.fixture
    def generator(self):
        return SparkGenerator()

    def test_clean_spark_code_removes_markdown_blocks(self, generator):
        """Test markdown code blocks are removed."""
        code = '```python\ndf = spark.read.csv("path")\n```'
        result = generator._clean_spark_code(code)
        
        assert "```" not in result
        assert "spark.read.csv" in result

    def test_clean_spark_code_preserves_valid_code(self, generator):
        """Test valid PySpark code is preserved."""
        code = """from pyspark.sql import functions as F

df = spark.read.parquet(f"{dataset_path}/orders")
result = df.filter(F.col("status") == "complete")"""
        result = generator._clean_spark_code(code)
        
        assert "from pyspark.sql" in result
        assert "spark.read.parquet" in result
        assert "dataset_path" in result

    def test_clean_spark_code_handles_empty_string(self, generator):
        """Test empty string returns empty."""
        result = generator._clean_spark_code("")
        assert result == ""


class TestSparkGeneratorMarkdownParsing:
    """Test _parse_problem_markdown method."""

    @pytest.fixture
    def generator(self):
        return SparkGenerator()

    def test_parse_problem_markdown_extracts_problem_statement(self, generator):
        """Test problem statement extraction."""
        markdown = """## Problem Statement
Optimize the revenue analytics pipeline.

## Dataset Context
Orders and products tables.

## Task
Find and fix 5 performance issues.

## Constraints
- No caching
- Optimize for scale
"""
        result = generator._parse_problem_markdown(markdown)
        
        assert "problem_statement" in result
        assert "revenue analytics" in result["problem_statement"]

    def test_parse_problem_markdown_extracts_task(self, generator):
        """Test task extraction."""
        markdown = """## Problem Statement
Test

## Task
Identify 5 inefficiencies and optimize them.
"""
        result = generator._parse_problem_markdown(markdown)
        
        assert "task" in result
        assert "inefficiencies" in result["task"]

    def test_parse_problem_markdown_extracts_constraints(self, generator):
        """Test constraints extraction."""
        markdown = """## Problem Statement
Test

## Constraints
- Do not use caching
- Must handle 1B rows
"""
        result = generator._parse_problem_markdown(markdown)
        
        assert "constraints" in result
        assert "caching" in result["constraints"]


class TestSparkGeneratorMetadataParsing:
    """Test metadata parsing methods."""

    @pytest.fixture
    def generator(self):
        return SparkGenerator()

    def test_parse_problem_metadata_valid_dict(self, generator):
        """Test parsing valid Python dict literal."""
        metadata_str = """{'difficulty': 'hard', 'expected_optimizations': 10}"""
        result = generator._parse_problem_metadata(metadata_str)
        
        assert result["difficulty"] == "hard"
        assert result["expected_optimizations"] == 10

    def test_parse_problem_metadata_with_grading(self, generator):
        """Test parsing metadata with grading array."""
        metadata_str = """{'difficulty': 'medium', 'grading': [
            {'optimization_name': 'broadcast_join', 'optimization_points': 20}
        ]}"""
        result = generator._parse_problem_metadata(metadata_str)
        
        assert result["difficulty"] == "medium"
        assert "grading" in result
        assert len(result["grading"]) == 1

    def test_parse_problem_metadata_invalid_returns_default(self, generator):
        """Test invalid metadata returns default dict."""
        result = generator._parse_problem_metadata("invalid")
        
        assert isinstance(result, dict)
        assert "difficulty" in result
        assert "expected_optimizations" in result

    def test_parse_question_metadata_valid_json(self, generator):
        """Test parsing valid JSON."""
        metadata_str = '{"optimization_focus": "join_strategy", "pipeline_type": "etl"}'
        result = generator._parse_question_metadata(metadata_str)
        
        assert result["optimization_focus"] == "join_strategy"
        assert result["pipeline_type"] == "etl"

    def test_parse_question_metadata_with_array(self, generator):
        """Test parsing JSON with array fields."""
        metadata_str = '{"optimizations_covered": ["broadcast", "predicate_pushdown"]}'
        result = generator._parse_question_metadata(metadata_str)
        
        assert "optimizations_covered" in result
        assert "broadcast" in result["optimizations_covered"]

    def test_parse_question_metadata_invalid_returns_empty(self, generator):
        """Test invalid JSON returns empty dict."""
        result = generator._parse_question_metadata("not json")
        
        assert result == {}
