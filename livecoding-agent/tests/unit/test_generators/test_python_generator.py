"""Unit tests for PythonGenerator helper methods.

Tests the parsing, cleaning, and formatting methods without LLM calls.
"""

import json
import pytest

from livecoding_agent.modules import PythonGenerator


class TestPythonGeneratorQuestionConfig:
    """Test _build_question_config method."""

    @pytest.fixture
    def generator(self):
        return PythonGenerator()

    def test_build_question_config_returns_json(self, generator):
        """Test _build_question_config returns valid JSON."""
        from livecoding_agent.models import QuestionDifficulty, Difficulty
        
        difficulty = QuestionDifficulty(level=Difficulty.LEVEL1, points=30)
        result = generator._build_question_config(1, difficulty)
        
        parsed = json.loads(result)
        assert isinstance(parsed, dict)

    def test_build_question_config_contains_fields(self, generator):
        """Test config contains required fields."""
        from livecoding_agent.models import QuestionDifficulty, Difficulty
        
        difficulty = QuestionDifficulty(level=Difficulty.MEDIUM, points=40)
        result = generator._build_question_config(3, difficulty)
        
        parsed = json.loads(result)
        assert parsed["question_number"] == 3
        assert "difficulty" in parsed
        assert parsed["difficulty"] in ["easy", "medium", "hard"]


class TestPythonGeneratorCodeCleaning:
    """Test _clean_python_code method."""

    @pytest.fixture
    def generator(self):
        return PythonGenerator()

    def test_clean_python_code_removes_markdown_blocks(self, generator):
        """Test markdown code blocks are removed."""
        code = "```python\ndef hello():\n    pass\n```"
        result = generator._clean_python_code(code)
        
        assert "```" not in result
        assert "def hello():" in result

    def test_clean_python_code_preserves_valid_code(self, generator):
        """Test valid Python code is preserved."""
        code = """def calculate(x, y):
    return x + y

result = calculate(1, 2)"""
        result = generator._clean_python_code(code)
        
        assert "def calculate(x, y):" in result
        assert "return x + y" in result

    def test_clean_python_code_handles_empty_string(self, generator):
        """Test empty string returns empty."""
        result = generator._clean_python_code("")
        assert result == ""

    def test_clean_python_code_strips_whitespace(self, generator):
        """Test leading/trailing whitespace is stripped."""
        code = "  \n\ndef hello():\n    pass\n\n  "
        result = generator._clean_python_code(code)
        
        assert not result.startswith(" ")
        assert not result.endswith(" ")


class TestPythonGeneratorMarkdownParsing:
    """Test _parse_problem_markdown method."""

    @pytest.fixture
    def generator(self):
        return PythonGenerator()

    def test_parse_problem_markdown_extracts_problem_statement(self, generator):
        """Test problem statement extraction."""
        markdown = """## Problem Statement
Implement a function to calculate totals.

## Constraints & Edge Cases
- Input may be empty
- Handle None values
"""
        result = generator._parse_problem_markdown(markdown)
        
        assert "problem_statement" in result
        assert "calculate totals" in result["problem_statement"]

    def test_parse_problem_markdown_extracts_constraints(self, generator):
        """Test constraints extraction."""
        markdown = """## Problem Statement
Test

## Constraints & Edge Cases
- Handle empty lists
- O(n) time complexity expected
"""
        result = generator._parse_problem_markdown(markdown)
        
        assert "constraints" in result
        assert "empty lists" in result["constraints"]

    def test_parse_problem_markdown_extracts_example(self, generator):
        """Test example extraction."""
        markdown = """## Problem Statement
Test

## Example
```python
Input: [1, 2, 3]
Output: 6
```
"""
        result = generator._parse_problem_markdown(markdown)
        
        assert "example" in result


class TestPythonGeneratorMetadataParsing:
    """Test metadata parsing methods."""

    @pytest.fixture
    def generator(self):
        return PythonGenerator()

    def test_parse_problem_metadata_valid_dict(self, generator):
        """Test parsing valid Python dict literal."""
        metadata_str = """{'difficulty': 'easy', 'category': 'hash_map', 'points': 30}"""
        result = generator._parse_problem_metadata(metadata_str)
        
        assert result["difficulty"] == "easy"
        assert result["category"] == "hash_map"

    def test_parse_problem_metadata_invalid_returns_default(self, generator):
        """Test invalid metadata returns default dict."""
        result = generator._parse_problem_metadata("invalid")
        
        assert isinstance(result, dict)
        assert "difficulty" in result
        assert "category" in result

    def test_parse_question_metadata_valid_json(self, generator):
        """Test parsing valid JSON."""
        metadata_str = '{"category": "two_pointer", "difficulty": "medium"}'
        result = generator._parse_question_metadata(metadata_str)
        
        assert result["category"] == "two_pointer"

    def test_parse_question_metadata_invalid_returns_empty(self, generator):
        """Test invalid JSON returns empty dict."""
        result = generator._parse_question_metadata("not json")
        
        assert result == {}
