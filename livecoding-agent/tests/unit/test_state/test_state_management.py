"""Unit tests for state management functions.

Tests state creation, merging, and update logic.
"""

import pytest

from livecoding_agent.graph.state import (
    AgentState,
    SectionState,
    create_initial_state,
    merge_section_state,
    merge_notebooks,
    merge_sections_list,
    merge_success,
    take_last_value,
)
from livecoding_agent.models import (
    AgentConfig,
    DatasetConfig,
    QuestionConfig,
    QuestionDifficulty,
    Difficulty,
    NotebookOutput,
)


class TestCreateInitialState:
    """Test create_initial_state function."""

    @pytest.fixture
    def sample_config(self):
        """Create a sample AgentConfig."""
        return AgentConfig(
            dataset=DatasetConfig(
                dataset_description="Generate an e-commerce dataset with customers and orders",
                problem_statement="Test problem",
                output_path="/test/path",
            ),
            sql_questions=QuestionConfig(
                difficulties=[
                    QuestionDifficulty(level=Difficulty.LEVEL1, points=20),
                    QuestionDifficulty(level=Difficulty.LEVEL2, points=30),
                ],
            ),
            python_questions=QuestionConfig(
                difficulties=[
                    QuestionDifficulty(level=Difficulty.LEVEL1, points=30),
                ],
            ),
            spark_questions=QuestionConfig(
                difficulties=[
                    QuestionDifficulty(level=Difficulty.LEVEL2, points=100),
                ],
            ),
        )

    def test_initial_state_has_config(self, sample_config):
        """Test initial state contains the config."""
        state = create_initial_state(sample_config)
        
        assert state["config"] == sample_config

    def test_initial_state_has_empty_dataset(self, sample_config):
        """Test initial state has no dataset."""
        state = create_initial_state(sample_config)
        
        assert state["dataset_schema"] is None
        assert state["dataset_notebook"] is None

    def test_initial_state_has_section_states(self, sample_config):
        """Test initial state has all section states."""
        state = create_initial_state(sample_config)
        
        assert "sql" in state
        assert "python" in state
        assert "spark" in state

    def test_initial_section_states_are_empty(self, sample_config):
        """Test section states start empty."""
        state = create_initial_state(sample_config)
        
        for section in ["sql", "python", "spark"]:
            assert state[section]["questions"] == []
            assert state[section]["validation_passed"] is False
            assert state[section]["retry_count"] == 0
            assert state[section]["completed"] is False

    def test_initial_state_has_empty_notebooks(self, sample_config):
        """Test initial state has empty notebooks list."""
        state = create_initial_state(sample_config)
        
        assert state["notebooks"] == []

    def test_initial_state_success_is_true(self, sample_config):
        """Test initial state starts with success=True."""
        state = create_initial_state(sample_config)
        
        assert state["success"] is True

    def test_initial_state_has_empty_messages(self, sample_config):
        """Test initial state has empty messages."""
        state = create_initial_state(sample_config)
        
        assert state["messages"] == []

    def test_initial_state_current_section(self, sample_config):
        """Test initial state starts at dataset section."""
        state = create_initial_state(sample_config)
        
        assert state["current_section"] == "dataset"


class TestMergeSectionState:
    """Test merge_section_state function."""

    def test_right_wins_for_all_fields(self):
        """Test right state values overwrite left."""
        left = SectionState(
            questions=[],
            validation_passed=False,
            retry_count=1,
            current_index=0,
            error_messages=["error1"],
            completed=False,
            section_metadata="old",
        )
        
        right = SectionState(
            questions=[],
            validation_passed=True,
            retry_count=2,
            current_index=5,
            error_messages=["error2"],
            completed=True,
            section_metadata="new",
        )
        
        result = merge_section_state(left, right)
        
        assert result["validation_passed"] is True
        assert result["retry_count"] == 2
        assert result["current_index"] == 5
        assert result["completed"] is True
        assert result["section_metadata"] == "new"

    def test_merge_with_empty_right_falls_back_to_left(self):
        """Test missing right values fall back to left."""
        left = SectionState(
            questions=[],
            validation_passed=True,
            retry_count=3,
            current_index=2,
            error_messages=["error"],
            completed=True,
            section_metadata="meta",
        )
        
        right = {}  # Empty dict
        
        result = merge_section_state(left, right)
        
        # Should fall back to left values
        assert result["validation_passed"] is True
        assert result["retry_count"] == 3

    def test_merge_preserves_questions_list(self):
        """Test questions list is properly merged."""
        from livecoding_agent.models import QuestionAnswer, Difficulty
        
        qa1 = QuestionAnswer(
            question_number=1,
            problem_markdown="Q1",
            starter_code="",
            answer_code="A1",
            explanation="",
            solution_hints="",
            problem_metadata={},
            question_text="Q1",
            difficulty=Difficulty.LEVEL1,
            points=20,
            concepts_tested=["test"],
            section="SQL",
        )
        
        qa2 = QuestionAnswer(
            question_number=2,
            problem_markdown="Q2",
            starter_code="",
            answer_code="A2",
            explanation="",
            solution_hints="",
            problem_metadata={},
            question_text="Q2",
            difficulty=Difficulty.LEVEL2,
            points=30,
            concepts_tested=["test"],
            section="SQL",
        )
        
        left = SectionState(
            questions=[qa1],
            validation_passed=False,
            retry_count=0,
            current_index=0,
            error_messages=[],
            completed=False,
            section_metadata="",
        )
        
        right = SectionState(
            questions=[qa1, qa2],  # Updated with more questions
            validation_passed=True,
            retry_count=0,
            current_index=2,
            error_messages=[],
            completed=True,
            section_metadata="",
        )
        
        result = merge_section_state(left, right)
        
        assert len(result["questions"]) == 2


class TestMergeNotebooks:
    """Test merge_notebooks function."""

    def test_merge_empty_lists(self):
        """Test merging empty lists."""
        result = merge_notebooks([], [])
        
        assert result == []

    def test_merge_left_empty(self):
        """Test merging when left is empty."""
        nb = NotebookOutput(
            filename="test.py",
            content="content",
            section="SQL",
            is_answer=False,
        )
        
        result = merge_notebooks([], [nb])
        
        assert len(result) == 1
        assert result[0].filename == "test.py"

    def test_merge_right_empty(self):
        """Test merging when right is empty."""
        nb = NotebookOutput(
            filename="test.py",
            content="content",
            section="SQL",
            is_answer=False,
        )
        
        result = merge_notebooks([nb], [])
        
        assert len(result) == 1

    def test_merge_deduplicates_by_filename(self):
        """Test notebooks with same filename are deduplicated."""
        nb_old = NotebookOutput(
            filename="test.py",
            content="old content",
            section="SQL",
            is_answer=False,
        )
        
        nb_new = NotebookOutput(
            filename="test.py",
            content="new content",
            section="SQL",
            is_answer=False,
        )
        
        result = merge_notebooks([nb_old], [nb_new])
        
        assert len(result) == 1
        assert result[0].content == "new content"  # Right wins

    def test_merge_combines_different_notebooks(self):
        """Test different notebooks are combined."""
        nb1 = NotebookOutput(
            filename="01_SQL.py",
            content="sql",
            section="SQL",
            is_answer=False,
        )
        
        nb2 = NotebookOutput(
            filename="02_Python.py",
            content="python",
            section="Python",
            is_answer=False,
        )
        
        result = merge_notebooks([nb1], [nb2])
        
        assert len(result) == 2


class TestMergeSectionsList:
    """Test merge_sections_list function."""

    def test_merge_empty_lists(self):
        """Test merging empty lists."""
        result = merge_sections_list([], [])
        
        assert result == []

    def test_merge_left_empty(self):
        """Test merging when left is empty."""
        result = merge_sections_list([], ["SQL"])
        
        assert "SQL" in result

    def test_merge_combines_unique(self):
        """Test duplicates are removed."""
        result = merge_sections_list(["SQL", "Python"], ["SQL", "Spark"])
        
        assert len(result) == 3
        assert set(result) == {"SQL", "Python", "Spark"}

    def test_merge_handles_none(self):
        """Test handles None inputs."""
        result = merge_sections_list(None, ["SQL"])
        
        assert "SQL" in result


class TestMergeSuccess:
    """Test merge_success function."""

    def test_both_true(self):
        """Test both True returns True."""
        assert merge_success(True, True) is True

    def test_left_false(self):
        """Test left False returns False."""
        assert merge_success(False, True) is False

    def test_right_false(self):
        """Test right False returns False."""
        assert merge_success(True, False) is False

    def test_both_false(self):
        """Test both False returns False."""
        assert merge_success(False, False) is False


class TestTakeLastValue:
    """Test take_last_value function."""

    def test_right_wins(self):
        """Test right value wins when both provided."""
        result = take_last_value("left", "right")
        
        assert result == "right"

    def test_right_empty_returns_left(self):
        """Test left is returned when right is empty."""
        result = take_last_value("left", "")
        
        assert result == "left"

    def test_both_empty(self):
        """Test both empty returns empty."""
        result = take_last_value("", "")
        
        assert result == ""


class TestSectionStateStructure:
    """Test SectionState TypedDict structure."""

    def test_section_state_has_all_fields(self):
        """Test SectionState has all required fields."""
        state = SectionState(
            questions=[],
            validation_passed=False,
            retry_count=0,
            current_index=0,
            error_messages=[],
            completed=False,
            section_metadata="",
        )
        
        assert "questions" in state
        assert "validation_passed" in state
        assert "retry_count" in state
        assert "current_index" in state
        assert "error_messages" in state
        assert "completed" in state
        assert "section_metadata" in state


class TestAgentStateStructure:
    """Test AgentState TypedDict structure."""

    def test_agent_state_annotations(self):
        """Test AgentState has expected annotations."""
        annotations = AgentState.__annotations__
        
        # Core fields
        assert "config" in annotations
        assert "dataset_schema" in annotations
        assert "dataset_notebook" in annotations
        
        # Section fields
        assert "sql" in annotations
        assert "python" in annotations
        assert "spark" in annotations
        
        # Output fields
        assert "notebooks" in annotations
        assert "metadata_csv" in annotations
        
        # Status fields
        assert "current_section" in annotations
        assert "completed_sections" in annotations
        assert "success" in annotations
        assert "error" in annotations
        assert "messages" in annotations
