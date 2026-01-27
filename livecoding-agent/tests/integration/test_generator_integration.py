"""Integration tests for generator modules with real LLM calls.

These tests validate the full generation pipeline including
parsing, cleaning, and metadata extraction.

Run with: pytest tests/integration/ -v -m integration
"""

import pytest

pytestmark = pytest.mark.integration


class TestSQLGeneratorIntegration:
    """Integration tests for SQLGenerator."""

    @pytest.fixture
    def generator(self, dspy_configured):
        """Create SQLGenerator instance."""
        from livecoding_agent.modules import SQLGenerator
        return SQLGenerator()

    def test_sql_generator_forward_returns_question_answer(
        self,
        generator,
        sample_dataset_schema,
    ):
        """Test forward() returns a valid QuestionAnswer."""
        from livecoding_agent.models import QuestionDifficulty, Difficulty, QuestionAnswer
        
        difficulty = QuestionDifficulty(level=Difficulty.LEVEL1, points=20)
        
        result = generator.forward(
            question_number=1,
            difficulty=difficulty,
            schema=sample_dataset_schema,
            previous_questions_metadata=[],
        )
        
        assert isinstance(result, QuestionAnswer)
        assert result.question_number == 1
        assert result.points == 20
        assert result.section == "SQL"

    def test_sql_generator_returns_cleaned_code(
        self,
        generator,
        sample_dataset_schema,
    ):
        """Test generator returns SQL without magic commands."""
        from livecoding_agent.models import QuestionDifficulty, Difficulty
        
        difficulty = QuestionDifficulty(level=Difficulty.LEVEL1, points=20)
        
        result = generator.forward(
            question_number=1,
            difficulty=difficulty,
            schema=sample_dataset_schema,
            previous_questions_metadata=[],
        )
        
        # Answer code should not contain magic commands
        assert "%sql" not in result.answer_code
        assert "# MAGIC" not in result.answer_code

    def test_sql_generator_returns_fixed_starter_code(
        self,
        generator,
        sample_dataset_schema,
    ):
        """Test generator returns fixed starter code."""
        from livecoding_agent.models import QuestionDifficulty, Difficulty
        
        difficulty = QuestionDifficulty(level=Difficulty.LEVEL1, points=20)
        
        result = generator.forward(
            question_number=1,
            difficulty=difficulty,
            schema=sample_dataset_schema,
            previous_questions_metadata=[],
        )
        
        # Starter code should be the fixed placeholder
        assert "TODO" in result.starter_code

    def test_sql_generator_stores_question_metadata(
        self,
        generator,
        sample_dataset_schema,
    ):
        """Test generator stores question metadata in problem_metadata."""
        from livecoding_agent.models import QuestionDifficulty, Difficulty
        
        difficulty = QuestionDifficulty(level=Difficulty.LEVEL1, points=20)
        
        result = generator.forward(
            question_number=1,
            difficulty=difficulty,
            schema=sample_dataset_schema,
            previous_questions_metadata=[],
        )
        
        assert "_question_metadata" in result.problem_metadata


class TestPythonGeneratorIntegration:
    """Integration tests for PythonGenerator."""

    @pytest.fixture
    def generator(self, dspy_configured):
        """Create PythonGenerator instance."""
        from livecoding_agent.modules import PythonGenerator
        return PythonGenerator()

    def test_python_generator_forward_returns_question_answer(
        self,
        generator,
    ):
        """Test forward() returns a valid QuestionAnswer."""
        from livecoding_agent.models import QuestionDifficulty, Difficulty, QuestionAnswer
        
        difficulty = QuestionDifficulty(level=Difficulty.LEVEL1, points=30)
        
        result = generator.forward(
            question_number=1,
            difficulty=difficulty,
            previous_questions_metadata=[],
        )
        
        assert isinstance(result, QuestionAnswer)
        assert result.question_number == 1
        assert result.points == 30
        assert result.section == "Python"

    def test_python_generator_returns_valid_code(
        self,
        generator,
    ):
        """Test generator returns syntactically valid Python."""
        from livecoding_agent.models import QuestionDifficulty, Difficulty
        
        difficulty = QuestionDifficulty(level=Difficulty.LEVEL1, points=30)
        
        result = generator.forward(
            question_number=1,
            difficulty=difficulty,
            previous_questions_metadata=[],
        )
        
        # Code should be syntactically valid
        code = result.answer_code
        if "```" in code:
            code = code.replace("```python", "").replace("```", "")
        
        compile(code.strip(), "<string>", "exec")


class TestSparkGeneratorIntegration:
    """Integration tests for SparkGenerator."""

    @pytest.fixture
    def generator(self, dspy_configured):
        """Create SparkGenerator instance."""
        from livecoding_agent.modules import SparkGenerator
        return SparkGenerator()

    def test_spark_generator_forward_returns_question_answer(
        self,
        generator,
        sample_dataset_schema,
    ):
        """Test forward() returns a valid QuestionAnswer."""
        from livecoding_agent.models import QuestionDifficulty, Difficulty, QuestionAnswer
        
        difficulty = QuestionDifficulty(level=Difficulty.LEVEL1, points=100)
        
        result = generator.forward(
            question_number=1,
            difficulty=difficulty,
            schema=sample_dataset_schema,
            previous_questions_metadata=[],
        )
        
        assert isinstance(result, QuestionAnswer)
        assert result.question_number == 1
        assert result.section == "Spark"

    def test_spark_generator_returns_inefficient_and_optimized(
        self,
        generator,
        sample_dataset_schema,
    ):
        """Test generator returns both inefficient and optimized code."""
        from livecoding_agent.models import QuestionDifficulty, Difficulty
        
        difficulty = QuestionDifficulty(level=Difficulty.LEVEL1, points=100)
        
        result = generator.forward(
            question_number=1,
            difficulty=difficulty,
            schema=sample_dataset_schema,
            previous_questions_metadata=[],
        )
        
        # Problem markdown should contain both code blocks
        # The starter_code contains the inefficient code
        # The answer_code contains the optimized code
        assert len(result.starter_code) > 0
        assert len(result.answer_code) > 0
        assert result.starter_code != result.answer_code


class TestMultipleQuestionGeneration:
    """Test generating multiple questions with uniqueness tracking."""

    @pytest.fixture
    def sql_generator(self, dspy_configured):
        from livecoding_agent.modules import SQLGenerator
        return SQLGenerator()

    def test_generate_two_questions_with_metadata_tracking(
        self,
        sql_generator,
        sample_dataset_schema,
    ):
        """Test generating two questions uses metadata for uniqueness."""
        from livecoding_agent.models import QuestionDifficulty, Difficulty
        
        difficulty = QuestionDifficulty(level=Difficulty.LEVEL1, points=20)
        
        # Generate first question
        result1 = sql_generator.forward(
            question_number=1,
            difficulty=difficulty,
            schema=sample_dataset_schema,
            previous_questions_metadata=[],
        )
        
        # Extract metadata for second question
        previous_metadata = []
        if "_question_metadata" in result1.problem_metadata:
            previous_metadata.append(result1.problem_metadata["_question_metadata"])
        
        # Generate second question with previous metadata
        result2 = sql_generator.forward(
            question_number=2,
            difficulty=difficulty,
            schema=sample_dataset_schema,
            previous_questions_metadata=previous_metadata,
        )
        
        # Questions should be different
        assert result1.answer_code != result2.answer_code
        
        # Both should have metadata
        assert "_question_metadata" in result1.problem_metadata
        assert "_question_metadata" in result2.problem_metadata
