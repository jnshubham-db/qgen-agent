"""Integration tests for workflow nodes and full pipeline.

These tests require a real LLM endpoint and validate
the complete workflow execution.

Run with: pytest tests/integration/ -v -m integration
"""

import pytest

pytestmark = pytest.mark.integration


class TestGenerateDatasetNode:
    """Integration tests for dataset generation node."""

    def test_generate_dataset_creates_schema(self, dspy_configured, sample_agent_config):
        """Test generate_dataset node creates valid schema."""
        from livecoding_agent.graph.state import create_initial_state
        from livecoding_agent.graph.nodes import generate_dataset
        
        state = create_initial_state(sample_agent_config)
        
        result = generate_dataset(state)
        
        assert "dataset_schema" in result
        assert result["dataset_schema"] is not None
        assert len(result["dataset_schema"].tables) > 0

    def test_generate_dataset_creates_notebook(self, dspy_configured, sample_agent_config):
        """Test generate_dataset node creates dataset notebook."""
        from livecoding_agent.graph.state import create_initial_state
        from livecoding_agent.graph.nodes import generate_dataset
        
        state = create_initial_state(sample_agent_config)
        
        result = generate_dataset(state)
        
        assert "dataset_notebook" in result
        assert result["dataset_notebook"] is not None
        assert "Dataset" in result["dataset_notebook"].section


class TestGenerateSQLNode:
    """Integration tests for SQL generation node."""

    @pytest.fixture
    def state_with_schema(self, dspy_configured, sample_agent_config, sample_dataset_schema):
        """Create state with dataset schema already populated."""
        from livecoding_agent.graph.state import create_initial_state
        
        state = create_initial_state(sample_agent_config)
        state["dataset_schema"] = sample_dataset_schema
        return state

    def test_generate_sql_creates_questions(self, state_with_schema):
        """Test generate_sql node creates SQL questions."""
        from livecoding_agent.graph.nodes import generate_sql
        
        result = generate_sql(state_with_schema)
        
        assert "sql" in result
        assert len(result["sql"]["questions"]) > 0

    def test_generate_sql_questions_have_metadata(self, state_with_schema):
        """Test generated SQL questions have metadata for uniqueness."""
        from livecoding_agent.graph.nodes import generate_sql
        
        result = generate_sql(state_with_schema)
        
        for qa in result["sql"]["questions"]:
            assert "_question_metadata" in qa.problem_metadata


class TestGeneratePythonNode:
    """Integration tests for Python generation node."""

    @pytest.fixture
    def state_with_schema(self, dspy_configured, sample_agent_config, sample_dataset_schema):
        """Create state with dataset schema already populated."""
        from livecoding_agent.graph.state import create_initial_state
        
        state = create_initial_state(sample_agent_config)
        state["dataset_schema"] = sample_dataset_schema
        return state

    def test_generate_python_creates_questions(self, state_with_schema):
        """Test generate_python node creates Python questions."""
        from livecoding_agent.graph.nodes import generate_python
        
        result = generate_python(state_with_schema)
        
        assert "python" in result
        assert len(result["python"]["questions"]) > 0


class TestGenerateSparkNode:
    """Integration tests for Spark generation node."""

    @pytest.fixture
    def state_with_schema(self, dspy_configured, sample_agent_config, sample_dataset_schema):
        """Create state with dataset schema already populated."""
        from livecoding_agent.graph.state import create_initial_state
        
        state = create_initial_state(sample_agent_config)
        state["dataset_schema"] = sample_dataset_schema
        return state

    def test_generate_spark_creates_questions(self, state_with_schema):
        """Test generate_spark node creates Spark questions."""
        from livecoding_agent.graph.nodes import generate_spark
        
        result = generate_spark(state_with_schema)
        
        assert "spark" in result
        assert len(result["spark"]["questions"]) > 0


class TestExtractQuestionMetadataHelper:
    """Integration tests for metadata extraction helper."""

    def test_extract_metadata_from_generated_questions(
        self,
        dspy_configured,
        sample_dataset_schema,
    ):
        """Test metadata extraction works with real generated questions."""
        from livecoding_agent.modules import SQLGenerator
        from livecoding_agent.graph.nodes import _extract_question_metadata
        from livecoding_agent.models import QuestionDifficulty, Difficulty
        
        generator = SQLGenerator()
        difficulty = QuestionDifficulty(level=Difficulty.LEVEL1, points=20)
        
        # Generate a question
        qa = generator.forward(
            question_number=1,
            difficulty=difficulty,
            schema=sample_dataset_schema,
            previous_questions_metadata=[],
        )
        
        # Extract metadata
        metadata_list = _extract_question_metadata([qa])
        
        assert len(metadata_list) == 1
        assert isinstance(metadata_list[0], dict)


class TestEndToEndMinimalWorkflow:
    """Minimal end-to-end workflow test."""

    @pytest.mark.slow
    def test_minimal_workflow_completes(self, dspy_configured, sample_agent_config):
        """Test minimal workflow runs to completion."""
        from livecoding_agent.graph.state import create_initial_state
        from livecoding_agent.graph.nodes import generate_dataset, generate_sql
        
        # Create initial state
        state = create_initial_state(sample_agent_config)
        
        # Run dataset generation
        dataset_result = generate_dataset(state)
        
        # Update state with results
        state["dataset_schema"] = dataset_result["dataset_schema"]
        state["dataset_notebook"] = dataset_result["dataset_notebook"]
        
        # Run SQL generation
        sql_result = generate_sql(state)
        
        # Verify workflow produced output
        assert dataset_result["dataset_schema"] is not None
        assert len(dataset_result["dataset_schema"].tables) > 0
        assert len(sql_result["sql"]["questions"]) > 0
