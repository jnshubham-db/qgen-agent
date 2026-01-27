"""Unit test fixtures with mocked DSPy responses.

These fixtures provide deterministic mock data for fast unit testing
without requiring a real LLM endpoint.
"""

import json
from dataclasses import dataclass
from typing import Any, Optional
from unittest.mock import MagicMock, patch

import pytest


# =============================================================================
# MOCK RESULT CLASSES
# =============================================================================


@dataclass
class MockDSPyResult:
    """Base mock class for DSPy signature results."""
    
    def __getattr__(self, name: str) -> Any:
        """Return empty string for any undefined attribute."""
        return ""


@dataclass
class MockSQLResult(MockDSPyResult):
    """Mock result for SQLQuestion signature."""
    
    problem_markdown: str = """## Problem Statement
Find the top 5 customers by total order value.

## Dataset Context
- **orders**: Contains order transactions
- **users**: Contains customer information

## Requirements
- Join orders with users
- Calculate total order value per customer
- Return top 5 by value

## Expected Output
| user_id | name | total_value |
|---------|------|-------------|
| U001 | Alice | 5000.00 |
"""
    solution_sql: str = """WITH customer_totals AS (
    SELECT 
        u.user_id,
        u.name,
        SUM(o.amount) as total_value
    FROM orders o
    JOIN users u ON o.user_id = u.user_id
    GROUP BY u.user_id, u.name
)
SELECT * FROM customer_totals
ORDER BY total_value DESC
LIMIT 5"""
    solution_explanation: str = """## Explanation
- Uses CTE for clarity
- Joins orders with users on user_id
- Groups by customer and sums amounts
- Orders descending and limits to 5"""
    solution_hints: str = """## Hints
- Hint 1: Think about how to aggregate order amounts per customer
- Hint 2: Consider using a CTE to make the query more readable"""
    problem_metadata: str = """{
    "difficulty": "easy",
    "concepts_to_test": ["JOIN", "GROUP BY", "ORDER BY"],
    "question_number": 1,
    "points": 20,
    "grading_criteria": "Full marks for correct join and aggregation"
}"""
    question_metadata: str = """{
    "question_number": 1,
    "difficulty": "easy",
    "primary_concept": "group_by_aggregation",
    "secondary_concepts": ["join", "order_by"],
    "business_scenario": "customer revenue analysis",
    "tables_used": ["orders", "users"],
    "output_granularity": "aggregated"
}"""


@dataclass
class MockPythonResult(MockDSPyResult):
    """Mock result for PythonQuestion signature."""
    
    problem_markdown: str = """## Problem Statement
Given a list of transactions, group them by category and return the total amount per category.

## Constraints & Edge Cases
- Input list may be empty
- Amounts are always positive floats
- Categories are strings

## Example
```python
Input: [{"category": "food", "amount": 10.0}, {"category": "food", "amount": 20.0}]
Output: {"food": 30.0}
```
"""
    starter_code: str = """def group_by_category(transactions: list[dict]) -> dict[str, float]:
    # TODO: Implement this function
    pass

# Example usage:
# result = group_by_category([{"category": "food", "amount": 10.0}])
# Expected: {"food": 10.0}
"""
    solution_code: str = """def group_by_category(transactions: list[dict]) -> dict[str, float]:
    \"\"\"Group transactions by category and sum amounts.\"\"\"
    result = {}
    for t in transactions:
        category = t["category"]
        amount = t["amount"]
        result[category] = result.get(category, 0.0) + amount
    return result
"""
    solution_explanation: str = """## Explanation
- Iterates through transactions once (O(n) time)
- Uses dict.get() for safe key access
- Space complexity O(k) where k is number of unique categories"""
    solution_hints: str = """## Hints
- Hint 1: Consider using a dictionary to accumulate totals
- Hint 2: dict.get() with a default value can simplify the logic"""
    problem_metadata: str = """{
    "difficulty": "easy",
    "category": "hash_map_grouping",
    "question_number": 1,
    "points": 30,
    "grading_criteria": "Correct grouping logic and edge case handling"
}"""
    question_metadata: str = """{
    "question_number": 1,
    "difficulty": "easy",
    "category": "hash_map_grouping",
    "data_types": ["list", "dict"],
    "business_scenario": "transaction categorization",
    "algorithm_pattern": "accumulator"
}"""


@dataclass
class MockSparkResult(MockDSPyResult):
    """Mock result for SparkQuestion signature."""
    
    problem_markdown: str = """## Problem Statement
Optimize a revenue analytics pipeline that joins orders with products.

## Dataset Context
- **orders**: Large transaction table (10M+ rows)
- **products**: Small product catalog (~50K rows)

## Task
Optimize the provided PySpark pipeline. Contains 5 inefficient patterns.

## Constraints
- Do not use caching or persisting
- Optimize for scale
"""
    inefficient_code: str = '''from pyspark.sql import functions as F

# Read data
orders_df = spark.read.csv(f"{dataset_path}/orders", header=True, inferSchema=True)
orders_df = orders_df.coalesce(1)
products_df = spark.read.csv(f"{dataset_path}/products", header=True, inferSchema=True)

# Join
result = orders_df.join(products_df, "product_id", "inner")

# Filter after join
result = result.filter(F.col("status") == "completed")

# Write
result.repartition(1000).write.format("json").save(f"{dataset_path}/output")
'''
    optimized_code: str = '''from pyspark.sql import functions as F
from pyspark.sql.types import StructType, StructField, StringType, DecimalType

# 1. Explicit schema: Avoid schema inference
orders_schema = StructType([...])

# 2. Filter before join: Predicate pushdown
orders_df = (spark.read.csv(f"{dataset_path}/orders", schema=orders_schema)
    .filter(F.col("status") == "completed"))

# 3. Broadcast small table: Avoid shuffle
products_df = spark.read.csv(f"{dataset_path}/products", header=True)
result = orders_df.join(F.broadcast(products_df), "product_id", "inner")

# 4. Reasonable partition count, Parquet format
result.coalesce(8).write.format("parquet").save(f"{dataset_path}/output")
'''
    solution_explanation: str = """## Explanation
- Removed coalesce(1) that destroyed parallelism
- Added predicate pushdown by filtering before join
- Used broadcast join for small dimension table
- Changed output format to Parquet
- Used reasonable partition count"""
    solution_hints: str = """## Hints
- Hint 1: Look at the physical plan - where are the shuffles?
- Hint 2: Consider the relative sizes of the tables being joined"""
    problem_metadata: str = """{
    "difficulty": "easy",
    "expected_optimizations": 5,
    "grading": [
        {"optimization_name": "broadcast_join", "optimization_points": 20},
        {"optimization_name": "predicate_pushdown", "optimization_points": 20}
    ]
}"""
    question_metadata: str = """{
    "question_number": 1,
    "difficulty": "easy",
    "optimization_focus": "join_strategy_broadcast",
    "optimizations_covered": ["broadcast_join", "predicate_pushdown", "format_optimization"],
    "pipeline_type": "etl_enrichment",
    "tables_used": ["orders", "products"]
}"""


# =============================================================================
# PYTEST FIXTURES
# =============================================================================


@pytest.fixture
def mock_sql_result():
    """Mock SQL signature result."""
    return MockSQLResult()


@pytest.fixture
def mock_python_result():
    """Mock Python signature result."""
    return MockPythonResult()


@pytest.fixture
def mock_spark_result():
    """Mock Spark signature result."""
    return MockSparkResult()


@pytest.fixture
def sample_dataset_schema_json():
    """Sample dataset schema as JSON string for testing."""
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
                },
                "primary_keys": ["user_id"],
                "join_keys": ["user_id"],
                "dataset_path": "/datasets/users",
            }
        },
    ], indent=2)


@pytest.fixture
def sample_question_config():
    """Sample question config as JSON string."""
    return json.dumps({
        "question_number": 1,
        "difficulty": "easy",
    })


@pytest.fixture
def mock_dspy_chain_of_thought():
    """Factory fixture to create mocked ChainOfThought instances."""
    def _create_mock(result_fixture):
        mock_cot = MagicMock()
        mock_cot.return_value = result_fixture
        return mock_cot
    return _create_mock


@pytest.fixture
def sample_question_answer():
    """Sample QuestionAnswer object for testing."""
    from livecoding_agent.models import QuestionAnswer, Difficulty
    
    return QuestionAnswer(
        question_number=1,
        problem_markdown="## Problem Statement\nTest problem",
        starter_code="-- TODO: Write query",
        answer_code="SELECT * FROM orders",
        explanation="Test explanation",
        solution_hints="## Hints\n- Hint 1",
        problem_metadata={
            "difficulty": "easy",
            "concepts_to_test": ["SELECT"],
            "_question_metadata": {
                "primary_concept": "select",
                "question_number": 1,
            }
        },
        question_text="Test question",
        difficulty=Difficulty.LEVEL1,
        points=20,
        concepts_tested=["SELECT"],
        section="SQL",
    )


@pytest.fixture
def sample_section_output():
    """Sample SectionOutput for testing."""
    from livecoding_agent.models import SectionOutput, QuestionAnswer, Difficulty
    
    qa = QuestionAnswer(
        question_number=1,
        problem_markdown="## Problem\nTest",
        starter_code="-- TODO",
        answer_code="SELECT 1",
        explanation="Test",
        solution_hints="## Hints",
        problem_metadata={},
        question_text="Test",
        difficulty=Difficulty.LEVEL1,
        points=20,
        concepts_tested=["test"],
        section="SQL",
    )
    
    return SectionOutput(
        section_name="SQL",
        questions=[qa],
        validation_passed=True,
        retry_count=0,
    )


@pytest.fixture
def sample_table_schema():
    """Sample TableSchema for testing."""
    from livecoding_agent.models import TableSchema
    
    return TableSchema(
        table_name="orders",
        columns=[
            {"name": "order_id", "type": "STRING", "description": "Order ID"},
            {"name": "user_id", "type": "STRING", "description": "User ID"},
            {"name": "amount", "type": "DECIMAL(10,2)", "description": "Amount"},
        ],
        row_count=1000000,
        description="Orders table",
        table_role="large",
        table_type="fact",
        primary_keys=["order_id"],
        join_keys=["user_id"],
    )
