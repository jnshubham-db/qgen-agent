"""Unit tests for SQLGenerator helper methods.

Tests the parsing, cleaning, and formatting methods without LLM calls.
"""

import json
import pytest

from livecoding_agent.modules import SQLGenerator
from livecoding_agent.models import DatasetSchema, TableSchema


class TestSQLGeneratorSchemaConversion:
    """Test _schema_to_json conversion method."""

    @pytest.fixture
    def generator(self):
        """Create generator instance (no LLM call needed for helper tests)."""
        return SQLGenerator()

    @pytest.fixture
    def sample_schema(self):
        """Sample DatasetSchema for testing."""
        return DatasetSchema(
            tables=[
                TableSchema(
                    table_name="orders",
                    columns=[
                        {"name": "order_id", "type": "STRING", "description": "Order ID"},
                        {"name": "amount", "type": "DECIMAL(10,2)", "description": "Amount"},
                    ],
                    row_count=1000,
                    description="Orders table",
                    primary_keys=["order_id"],
                    join_keys=["user_id"],
                ),
                TableSchema(
                    table_name="users",
                    columns=[
                        {"name": "user_id", "type": "STRING", "description": "User ID"},
                        {"name": "name", "type": "STRING", "description": "Name"},
                    ],
                    row_count=100,
                    description="Users table",
                    primary_keys=["user_id"],
                    join_keys=["user_id"],
                ),
            ],
            domain="ecommerce",
            problem_statement="Test problem",
        )

    def test_schema_to_json_returns_valid_json(self, generator, sample_schema):
        """Test _schema_to_json returns valid JSON string."""
        result = generator._schema_to_json(sample_schema)
        
        # Should be valid JSON
        parsed = json.loads(result)
        assert isinstance(parsed, list)
        assert len(parsed) == 2

    def test_schema_to_json_contains_table_names(self, generator, sample_schema):
        """Test _schema_to_json includes table names as keys."""
        result = generator._schema_to_json(sample_schema)
        parsed = json.loads(result)
        
        # Each element should have a table name key
        table_names = []
        for item in parsed:
            table_names.extend(item.keys())
        
        assert "orders" in table_names
        assert "users" in table_names

    def test_schema_to_json_contains_column_schema(self, generator, sample_schema):
        """Test _schema_to_json includes column schema."""
        result = generator._schema_to_json(sample_schema)
        parsed = json.loads(result)
        
        # Find orders table
        orders_table = next((item["orders"] for item in parsed if "orders" in item), None)
        assert orders_table is not None
        assert "schema" in orders_table
        assert "order_id" in orders_table["schema"]

    def test_schema_to_json_contains_keys(self, generator, sample_schema):
        """Test _schema_to_json includes primary and join keys."""
        result = generator._schema_to_json(sample_schema)
        parsed = json.loads(result)
        
        orders_table = next((item["orders"] for item in parsed if "orders" in item), None)
        assert "primary_keys" in orders_table
        assert "join_keys" in orders_table


class TestSQLGeneratorQuestionConfig:
    """Test _build_question_config method."""

    @pytest.fixture
    def generator(self):
        return SQLGenerator()

    def test_build_question_config_returns_json(self, generator):
        """Test _build_question_config returns valid JSON."""
        from livecoding_agent.models import QuestionDifficulty, Difficulty
        
        difficulty = QuestionDifficulty(level=Difficulty.LEVEL1, points=20)
        result = generator._build_question_config(1, difficulty)
        
        parsed = json.loads(result)
        assert isinstance(parsed, dict)

    def test_build_question_config_contains_question_number(self, generator):
        """Test config contains question_number."""
        from livecoding_agent.models import QuestionDifficulty, Difficulty
        
        difficulty = QuestionDifficulty(level=Difficulty.LEVEL1, points=20)
        result = generator._build_question_config(5, difficulty)
        
        parsed = json.loads(result)
        assert parsed["question_number"] == 5

    def test_build_question_config_has_difficulty_field(self, generator):
        """Test config has difficulty field."""
        from livecoding_agent.models import QuestionDifficulty, Difficulty
        
        difficulty = QuestionDifficulty(level=Difficulty.EASY, points=20)
        result = generator._build_question_config(1, difficulty)
        
        parsed = json.loads(result)
        assert "difficulty" in parsed
        assert parsed["difficulty"] in ["easy", "medium", "hard"]

    def test_build_question_config_difficulty_is_string(self, generator):
        """Test difficulty is a valid string."""
        from livecoding_agent.models import QuestionDifficulty, Difficulty
        
        difficulty = QuestionDifficulty(level=Difficulty.MEDIUM, points=30)
        result = generator._build_question_config(1, difficulty)
        
        parsed = json.loads(result)
        assert isinstance(parsed["difficulty"], str)

    def test_build_question_config_hard_difficulty(self, generator):
        """Test HARD produces 'hard'."""
        from livecoding_agent.models import QuestionDifficulty, Difficulty
        
        difficulty = QuestionDifficulty(level=Difficulty.HARD, points=40)
        result = generator._build_question_config(1, difficulty)
        
        parsed = json.loads(result)
        assert parsed["difficulty"] == "hard"


class TestSQLGeneratorCodeCleaning:
    """Test _clean_sql_code method."""

    @pytest.fixture
    def generator(self):
        return SQLGenerator()

    def test_clean_sql_code_removes_markdown_blocks(self, generator):
        """Test markdown code blocks are removed."""
        sql = "```sql\nSELECT * FROM orders\n```"
        result = generator._clean_sql_code(sql)
        
        assert "```" not in result
        assert "SELECT * FROM orders" in result

    def test_clean_sql_code_removes_sql_magic(self, generator):
        """Test %sql magic command is removed."""
        sql = "%sql\nSELECT * FROM orders"
        result = generator._clean_sql_code(sql)
        
        assert "%sql" not in result
        assert "SELECT * FROM orders" in result

    def test_clean_sql_code_removes_magic_prefix(self, generator):
        """Test # MAGIC %sql prefix is removed."""
        sql = "# MAGIC %sql\n# MAGIC SELECT * FROM orders"
        result = generator._clean_sql_code(sql)
        
        assert "# MAGIC %sql" not in result
        assert "SELECT * FROM orders" in result

    def test_clean_sql_code_preserves_valid_sql(self, generator):
        """Test valid SQL is preserved."""
        sql = """WITH cte AS (
    SELECT * FROM orders
)
SELECT * FROM cte"""
        result = generator._clean_sql_code(sql)
        
        assert "WITH cte AS" in result
        assert "SELECT * FROM cte" in result

    def test_clean_sql_code_handles_empty_string(self, generator):
        """Test empty string returns empty."""
        result = generator._clean_sql_code("")
        assert result == ""


class TestSQLGeneratorMarkdownParsing:
    """Test _parse_problem_markdown method."""

    @pytest.fixture
    def generator(self):
        return SQLGenerator()

    def test_parse_problem_markdown_extracts_problem_statement(self, generator):
        """Test problem statement extraction."""
        markdown = """## Problem Statement
Find the top customers.

## Dataset Context
Orders and users tables.

## Requirements
- Join tables
- Aggregate

## Expected Output
| col1 | col2 |
"""
        result = generator._parse_problem_markdown(markdown)
        
        assert "problem_statement" in result
        assert "Find the top customers" in result["problem_statement"]

    def test_parse_problem_markdown_extracts_dataset_context(self, generator):
        """Test dataset context extraction."""
        markdown = """## Problem Statement
Test

## Dataset Context
The orders table contains transactions.

## Requirements
Test
"""
        result = generator._parse_problem_markdown(markdown)
        
        assert "dataset_context" in result
        assert "orders table" in result["dataset_context"]

    def test_parse_problem_markdown_extracts_requirements(self, generator):
        """Test requirements extraction."""
        markdown = """## Problem Statement
Test

## Requirements
- Join orders with users
- Calculate totals
"""
        result = generator._parse_problem_markdown(markdown)
        
        assert "requirements" in result
        assert "Join orders" in result["requirements"]

    def test_parse_problem_markdown_handles_missing_sections(self, generator):
        """Test handling of missing sections."""
        markdown = "Just some text without sections"
        result = generator._parse_problem_markdown(markdown)
        
        # Should return dict with empty values
        assert isinstance(result, dict)


class TestSQLGeneratorMetadataParsing:
    """Test _parse_problem_metadata and _parse_question_metadata methods."""

    @pytest.fixture
    def generator(self):
        return SQLGenerator()

    def test_parse_problem_metadata_valid_dict(self, generator):
        """Test parsing valid Python dict literal."""
        metadata_str = """{'difficulty': 'easy', 'points': 20}"""
        result = generator._parse_problem_metadata(metadata_str)
        
        assert result["difficulty"] == "easy"
        assert result["points"] == 20

    def test_parse_problem_metadata_with_markdown(self, generator):
        """Test parsing with markdown code block."""
        metadata_str = """```python
{'difficulty': 'medium', 'points': 30}
```"""
        result = generator._parse_problem_metadata(metadata_str)
        
        assert result["difficulty"] == "medium"

    def test_parse_problem_metadata_invalid_returns_default(self, generator):
        """Test invalid metadata returns default dict."""
        result = generator._parse_problem_metadata("invalid{}")
        
        assert isinstance(result, dict)
        assert "difficulty" in result

    def test_parse_question_metadata_valid_json(self, generator):
        """Test parsing valid JSON."""
        metadata_str = '{"primary_concept": "join", "question_number": 1}'
        result = generator._parse_question_metadata(metadata_str)
        
        assert result["primary_concept"] == "join"
        assert result["question_number"] == 1

    def test_parse_question_metadata_with_markdown(self, generator):
        """Test parsing with markdown code block."""
        metadata_str = """```json
{"primary_concept": "cte", "difficulty": "hard"}
```"""
        result = generator._parse_question_metadata(metadata_str)
        
        assert result["primary_concept"] == "cte"

    def test_parse_question_metadata_invalid_returns_empty(self, generator):
        """Test invalid JSON returns empty dict."""
        result = generator._parse_question_metadata("not valid json")
        
        assert result == {}
