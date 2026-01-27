"""Integration test fixtures with real DSPy/LLM configuration.

These fixtures require a real LLM endpoint and are used for
integration tests that validate actual LLM responses.

Tests using these fixtures should be marked with @pytest.mark.integration.
"""

import json
import os
import pytest

# Skip all integration tests if LLM not configured
def pytest_collection_modifyitems(config, items):
    """Skip integration tests if LLM is not configured."""
    # Check for LLM environment variables
    has_llm = any([
        os.environ.get("OPENAI_API_KEY"),
        os.environ.get("ANTHROPIC_API_KEY"),
        os.environ.get("DATABRICKS_TOKEN"),
        os.environ.get("AZURE_OPENAI_API_KEY"),
    ])
    
    if not has_llm:
        skip_integration = pytest.mark.skip(reason="LLM not configured (set OPENAI_API_KEY or similar)")
        for item in items:
            if "integration" in item.keywords:
                item.add_marker(skip_integration)


@pytest.fixture(scope="session")
def dspy_configured():
    """Ensure DSPy is configured with a real LLM.
    
    This fixture sets up DSPy configuration for the test session.
    It uses environment variables to determine which LLM to use.
    """
    import dspy
    
    # Try to configure DSPy with available LLM
    configured = False
    
    # Try OpenAI first
    if os.environ.get("OPENAI_API_KEY"):
        try:
            lm = dspy.LM(
                model="openai/gpt-4o-mini",
                api_key=os.environ["OPENAI_API_KEY"],
            )
            dspy.configure(lm=lm)
            configured = True
        except Exception:
            pass
    
    # Try Anthropic
    if not configured and os.environ.get("ANTHROPIC_API_KEY"):
        try:
            lm = dspy.LM(
                model="anthropic/claude-3-haiku-20240307",
                api_key=os.environ["ANTHROPIC_API_KEY"],
            )
            dspy.configure(lm=lm)
            configured = True
        except Exception:
            pass
    
    # Try Azure OpenAI
    if not configured and os.environ.get("AZURE_OPENAI_API_KEY"):
        try:
            lm = dspy.LM(
                model="azure/gpt-4o-mini",
                api_key=os.environ["AZURE_OPENAI_API_KEY"],
                api_base=os.environ.get("AZURE_OPENAI_ENDPOINT"),
            )
            dspy.configure(lm=lm)
            configured = True
        except Exception:
            pass
    
    if not configured:
        pytest.skip("No LLM configured for integration tests")
    
    return True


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
                "row_count": 1000000,
                "context": "Large fact table with order transactions",
                "dataset_path": "/datasets/ecommerce",
            }
        },
        {
            "users": {
                "schema": {
                    "user_id": "STRING",
                    "name": "STRING",
                    "email": "STRING",
                    "tier": "STRING",
                    "signup_date": "DATE",
                },
                "primary_keys": ["user_id"],
                "join_keys": ["user_id"],
                "row_count": 50000,
                "context": "Small dimension table with user profiles",
                "dataset_path": "/datasets/ecommerce",
            }
        },
        {
            "products": {
                "schema": {
                    "product_id": "STRING",
                    "name": "STRING",
                    "category": "STRING",
                    "price": "DECIMAL(10,2)",
                },
                "primary_keys": ["product_id"],
                "join_keys": ["product_id"],
                "row_count": 5000,
                "context": "Small dimension table with product catalog",
                "dataset_path": "/datasets/ecommerce",
            }
        },
    ], indent=2)


@pytest.fixture
def sample_question_config_easy():
    """Sample easy question config."""
    return json.dumps({
        "question_number": 1,
        "difficulty": "easy",
    })


@pytest.fixture
def sample_question_config_medium():
    """Sample medium question config."""
    return json.dumps({
        "question_number": 2,
        "difficulty": "medium",
    })


@pytest.fixture
def sample_question_config_hard():
    """Sample hard question config."""
    return json.dumps({
        "question_number": 3,
        "difficulty": "hard",
    })


@pytest.fixture
def sample_previous_questions_empty():
    """Empty previous questions metadata."""
    return "[]"


@pytest.fixture
def sample_previous_questions_one():
    """Previous questions metadata with one question."""
    return json.dumps([
        {
            "question_number": 1,
            "difficulty": "easy",
            "primary_concept": "group_by_aggregation",
            "secondary_concepts": ["join", "order_by"],
            "business_scenario": "customer revenue analysis",
            "tables_used": ["orders", "users"],
            "output_granularity": "aggregated",
        }
    ])


@pytest.fixture
def sample_agent_config():
    """Sample AgentConfig for integration tests."""
    from livecoding_agent.models import (
        AgentConfig, DatasetConfig, QuestionConfig,
        QuestionDifficulty, Difficulty
    )
    
    return AgentConfig(
        dataset=DatasetConfig(
            dataset_description="Generate an e-commerce dataset with customers, orders, and products for analyzing purchase patterns",
            problem_statement="E-commerce analytics for interview questions",
            output_path="/test/datasets",
        ),
        sql_questions=QuestionConfig(
            difficulties=[
                QuestionDifficulty(level=Difficulty.LEVEL1, points=20),
            ],
        ),
        python_questions=QuestionConfig(
            difficulties=[
                QuestionDifficulty(level=Difficulty.LEVEL1, points=30),
            ],
        ),
        spark_questions=QuestionConfig(
            difficulties=[
                QuestionDifficulty(level=Difficulty.LEVEL1, points=100),
            ],
        ),
    )


@pytest.fixture
def sample_dataset_schema():
    """Sample DatasetSchema object for integration tests."""
    from livecoding_agent.models import DatasetSchema, TableSchema
    
    return DatasetSchema(
        tables=[
            TableSchema(
                table_name="orders",
                columns=[
                    {"name": "order_id", "type": "STRING", "description": "Unique order ID"},
                    {"name": "user_id", "type": "STRING", "description": "User who placed the order"},
                    {"name": "amount", "type": "DECIMAL(10,2)", "description": "Order amount"},
                    {"name": "status", "type": "STRING", "description": "Order status"},
                ],
                row_count=1000000,
                description="Order transactions table",
                table_role="large",
                table_type="fact",
                primary_keys=["order_id"],
                join_keys=["user_id"],
            ),
            TableSchema(
                table_name="users",
                columns=[
                    {"name": "user_id", "type": "STRING", "description": "Unique user ID"},
                    {"name": "name", "type": "STRING", "description": "User name"},
                    {"name": "tier", "type": "STRING", "description": "Membership tier"},
                ],
                row_count=50000,
                description="User dimension table",
                table_role="small",
                table_type="dimension",
                primary_keys=["user_id"],
                join_keys=["user_id"],
            ),
        ],
        domain="ecommerce",
        problem_statement="E-commerce analytics",
    )
