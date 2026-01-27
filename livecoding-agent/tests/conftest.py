"""Pytest configuration and shared fixtures for signature tests."""

import os
from pathlib import Path

import pytest

# Import the existing configure_dspy from the main codebase
# This automatically loads .env and uses DATABRICKS_LLM_ENDPOINT
from livecoding_agent.config import configure_dspy, settings


@pytest.fixture(scope="session")
def dspy_lm():
    """Session-scoped fixture to configure DSPy LLM once for all tests."""
    return configure_dspy()


@pytest.fixture
def sample_dataset_config():
    """Sample dataset configuration for testing."""
    from livecoding_agent.models import DatasetConfig
    
    return DatasetConfig(
        dataset_description="Generate an e-commerce dataset with customers, orders, and products for analyzing purchase patterns",
        problem_statement="An e-commerce platform wants to analyze customer orders and user behavior.",
        large_table_rows=1000000,
        small_table_rows=10000,
        output_path="/Workspace/Shared/test_datasets",
    )


@pytest.fixture
def sample_dataset_schema():
    """Sample dataset schema for testing question generators."""
    from livecoding_agent.models import DatasetSchema, TableSchema
    
    return DatasetSchema(
        tables=[
            TableSchema(
                table_name="orders",
                columns=[
                    {"name": "order_id", "type": "STRING", "description": "Unique order ID"},
                    {"name": "user_id", "type": "STRING", "description": "User ID who placed the order"},
                    {"name": "amount", "type": "DECIMAL(10,2)", "description": "Order amount"},
                    {"name": "status", "type": "STRING", "description": "Order status"},
                    {"name": "created_at", "type": "TIMESTAMP", "description": "Order creation time"},
                ],
                row_count=1000000,
                description="Orders fact table containing all customer orders",
                table_role="large",
                table_type="fact",
                primary_keys=["order_id"],
                join_keys=["user_id"],
            ),
            TableSchema(
                table_name="users",
                columns=[
                    {"name": "user_id", "type": "STRING", "description": "Unique user ID"},
                    {"name": "name", "type": "STRING", "description": "User full name"},
                    {"name": "email", "type": "STRING", "description": "User email"},
                    {"name": "tier", "type": "STRING", "description": "User tier (bronze, silver, gold)"},
                    {"name": "joined_at", "type": "TIMESTAMP", "description": "User registration date"},
                ],
                row_count=10000,
                description="Users dimension table with customer information",
                table_role="small",
                table_type="dimension",
                primary_keys=["user_id"],
                join_keys=["user_id"],
            ),
        ],
        join_keys=[
            {
                "left_table": "orders",
                "right_table": "users",
                "join_keys": [{"left_column": "user_id", "right_column": "user_id"}],
                "relationship": "many-to-one",
            }
        ],
        domain="ecommerce",
        problem_statement="An e-commerce platform wants to analyze customer orders and user behavior.",
    )


@pytest.fixture
def sample_question_difficulty():
    """Sample question difficulty configuration."""
    from livecoding_agent.models import QuestionDifficulty, Difficulty
    
    return QuestionDifficulty(
        level=Difficulty.LEVEL2,
        points=30,
        concepts=["window functions", "aggregation"],
    )
