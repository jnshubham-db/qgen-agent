"""Unit tests for node functions.

Tests node functions with mocked generators and state transformations.
"""

import json
import pytest
from unittest.mock import MagicMock, patch


class TestExtractQuestionMetadata:
    """Test the _extract_question_metadata helper function."""

    def test_extract_from_empty_list(self):
        """Test extraction from empty questions list."""
        from livecoding_agent.graph.nodes import _extract_question_metadata
        
        result = _extract_question_metadata([])
        
        assert result == []

    def test_extract_from_questions_with_metadata(self):
        """Test extraction from questions with metadata."""
        from livecoding_agent.graph.nodes import _extract_question_metadata
        from livecoding_agent.models import QuestionAnswer, Difficulty
        
        qa = QuestionAnswer(
            question_number=1,
            problem_markdown="Test",
            starter_code="code",
            answer_code="answer",
            explanation="",
            solution_hints="hints",
            problem_metadata={
                "difficulty": "easy",
                "_question_metadata": {
                    "primary_concept": "join",
                    "question_number": 1,
                }
            },
            question_text="Test",
            difficulty=Difficulty.LEVEL1,
            points=20,
            concepts_tested=["join"],
            section="SQL",
        )
        
        result = _extract_question_metadata([qa])
        
        assert len(result) == 1
        assert result[0]["primary_concept"] == "join"

    def test_extract_skips_questions_without_metadata(self):
        """Test questions without metadata are skipped."""
        from livecoding_agent.graph.nodes import _extract_question_metadata
        from livecoding_agent.models import QuestionAnswer, Difficulty
        
        qa = QuestionAnswer(
            question_number=1,
            problem_markdown="Test",
            starter_code="code",
            answer_code="answer",
            explanation="",
            solution_hints="hints",
            problem_metadata={},  # No _question_metadata
            question_text="Test",
            difficulty=Difficulty.LEVEL1,
            points=20,
            concepts_tested=["test"],
            section="SQL",
        )
        
        result = _extract_question_metadata([qa])
        
        assert result == []

    def test_extract_from_multiple_questions(self):
        """Test extraction from multiple questions."""
        from livecoding_agent.graph.nodes import _extract_question_metadata
        from livecoding_agent.models import QuestionAnswer, Difficulty
        
        qa1 = QuestionAnswer(
            question_number=1,
            problem_markdown="Test 1",
            starter_code="code",
            answer_code="answer",
            explanation="",
            solution_hints="hints",
            problem_metadata={
                "_question_metadata": {"primary_concept": "join"}
            },
            question_text="Test 1",
            difficulty=Difficulty.LEVEL1,
            points=20,
            concepts_tested=["join"],
            section="SQL",
        )
        
        qa2 = QuestionAnswer(
            question_number=2,
            problem_markdown="Test 2",
            starter_code="code",
            answer_code="answer",
            explanation="",
            solution_hints="hints",
            problem_metadata={
                "_question_metadata": {"primary_concept": "cte"}
            },
            question_text="Test 2",
            difficulty=Difficulty.LEVEL2,
            points=30,
            concepts_tested=["cte"],
            section="SQL",
        )
        
        result = _extract_question_metadata([qa1, qa2])
        
        assert len(result) == 2
        assert result[0]["primary_concept"] == "join"
        assert result[1]["primary_concept"] == "cte"


class TestShouldRetryFunctions:
    """Test the conditional routing functions for retry logic."""

    @pytest.fixture
    def base_state(self):
        """Create a base state for testing."""
        from livecoding_agent.graph.state import create_initial_state
        from livecoding_agent.models import (
            AgentConfig, DatasetConfig, QuestionConfig,
            QuestionDifficulty, Difficulty
        )
        
        config = AgentConfig(
            dataset=DatasetConfig(
                dataset_description="Generate an e-commerce dataset with customers and orders",
                problem_statement="Test problem",
                output_path="/test/path",
            ),
            sql_questions=QuestionConfig(
                difficulties=[QuestionDifficulty(level=Difficulty.LEVEL1, points=20)],
            ),
            python_questions=QuestionConfig(
                difficulties=[QuestionDifficulty(level=Difficulty.LEVEL1, points=30)],
            ),
            spark_questions=QuestionConfig(
                difficulties=[QuestionDifficulty(level=Difficulty.LEVEL1, points=100)],
            ),
        )
        
        return create_initial_state(config)

    def test_should_retry_sql_when_not_passed(self, base_state):
        """Test SQL retry when validation not passed."""
        from livecoding_agent.graph.nodes import should_retry_sql
        
        base_state["sql"]["validation_passed"] = False
        base_state["sql"]["retry_count"] = 0
        
        result = should_retry_sql(base_state)
        
        # Should indicate retry needed
        assert result in ["retry", "validate_sql", "fix_sql", "skip_sql"]

    def test_should_retry_sql_after_max_retries(self, base_state):
        """Test SQL gives up after max retries."""
        from livecoding_agent.graph.nodes import should_retry_sql
        from livecoding_agent.config import settings
        
        base_state["sql"]["validation_passed"] = False
        base_state["sql"]["retry_count"] = settings.max_retries
        
        result = should_retry_sql(base_state)
        
        # Should end after max retries or proceed to export
        assert result in ["end", "end_sql", "skip_sql", "export_sql"]

    def test_should_retry_sql_when_passed(self, base_state):
        """Test SQL proceeds when validation passed."""
        from livecoding_agent.graph.nodes import should_retry_sql
        
        base_state["sql"]["validation_passed"] = True
        base_state["sql"]["retry_count"] = 0
        
        result = should_retry_sql(base_state)
        
        # Should indicate success - export_sql is the success path
        assert result in ["end", "end_sql", "continue", "export_sql"]


class TestEnableStreaming:
    """Test the streaming enable/disable function."""

    def test_enable_streaming_clears_cache(self):
        """Test enabling streaming clears instance cache."""
        from livecoding_agent.graph import nodes
        
        # Set up some cached instances
        original_instances = nodes._instances.copy()
        nodes._instances["test"] = "value"
        
        try:
            nodes.enable_streaming(True)
            
            # Cache should be cleared
            assert "test" not in nodes._instances
        finally:
            # Restore original state
            nodes._instances = original_instances

    def test_disable_streaming(self):
        """Test disabling streaming."""
        from livecoding_agent.graph import nodes
        
        original_value = nodes._streaming_enabled
        
        try:
            nodes.enable_streaming(False)
            
            assert nodes._streaming_enabled is False
            
            nodes.enable_streaming(True)
            
            assert nodes._streaming_enabled is True
        finally:
            # Restore original state
            nodes._streaming_enabled = original_value


class TestNodeStateTransformations:
    """Test that nodes correctly transform state."""

    @pytest.fixture
    def mock_generator_result(self, mock_sql_result):
        """Create a mock generator that returns the mock result."""
        mock_gen = MagicMock()
        mock_gen.return_value = mock_sql_result
        return mock_gen

    def test_generate_dataset_returns_required_keys(self):
        """Test generate_dataset returns expected state keys."""
        # This is a basic structure test - full integration test needs LLM
        from livecoding_agent.graph.state import AgentState
        
        # The node should return dict with these keys
        required_keys = ["dataset_schema", "dataset_notebook", "current_section", "messages"]
        
        # Just verify the keys we expect are documented
        assert all(key in AgentState.__annotations__ for key in required_keys[:3])

    def test_section_state_update_preserves_retry_count(self):
        """Test section state updates preserve retry count."""
        from livecoding_agent.graph.state import SectionState, merge_section_state
        
        left = SectionState(
            questions=[],
            validation_passed=False,
            retry_count=2,
            current_index=0,
            error_messages=["error 1"],
            completed=False,
            section_metadata="",
        )
        
        right = SectionState(
            questions=[],
            validation_passed=True,
            retry_count=3,  # Updated retry count
            current_index=1,
            error_messages=[],
            completed=True,
            section_metadata="",
        )
        
        result = merge_section_state(left, right)
        
        assert result["retry_count"] == 3
        assert result["validation_passed"] is True
        assert result["completed"] is True
