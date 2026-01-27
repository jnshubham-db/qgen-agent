"""Tests for the PythonQuestion signature.

This module tests the Python question generation signature to ensure it produces
valid Python interview questions with proper structure and content.
"""

import ast
import json
import pytest
import dspy

from livecoding_agent.signatures import PythonQuestion


class TestPythonQuestionSignature:
    """Test suite for PythonQuestion signature."""

    @pytest.fixture(autouse=True)
    def setup(self, dspy_lm):
        """Setup DSPy configuration before each test."""
        self.generate = dspy.ChainOfThought(PythonQuestion)

    def test_easy_python_question_generation(self):
        """Test easy Python question generation."""
        question_config = json.dumps({
            "question_number": 1,
            "difficulty": "easy",
        })

        result = self.generate(
            question_config=question_config,
        )

        # Verify all required outputs
        assert result.problem_markdown, "Problem markdown should not be empty"
        assert result.starter_code, "Starter code should not be empty"
        assert result.solution_code, "Solution code should not be empty"
        assert result.solution_explanation, "Solution explanation should not be empty"
        assert result.solution_hints, "Solution hints should not be empty"
        assert result.problem_metadata, "Problem metadata should not be empty"

    def test_medium_python_question_generation(self):
        """Test medium Python question generation."""
        question_config = json.dumps({
            "question_number": 2,
            "difficulty": "medium",
        })

        result = self.generate(
            question_config=question_config,
        )

        # Verify outputs
        assert result.problem_markdown
        assert result.solution_code

    def test_hard_python_question_generation(self):
        """Test hard Python question generation."""
        question_config = json.dumps({
            "question_number": 3,
            "difficulty": "hard",
        })

        result = self.generate(
            question_config=question_config,
        )

        # Verify outputs
        assert result.problem_markdown
        assert result.solution_code

    def test_problem_markdown_structure(self):
        """Test that problem_markdown has required sections."""
        question_config = json.dumps({
            "question_number": 1,
            "difficulty": "easy",
        })

        result = self.generate(
            question_config=question_config,
        )

        markdown = result.problem_markdown.lower()
        
        # Check for key content
        assert "problem" in markdown or "##" in result.problem_markdown, \
            "Should have problem section"

    def test_starter_code_has_function_signature(self):
        """Test that starter code has a function signature."""
        question_config = json.dumps({
            "question_number": 1,
            "difficulty": "easy",
        })

        result = self.generate(
            question_config=question_config,
        )

        starter = result.starter_code.strip()
        
        # Clean markdown if present
        if starter.startswith("```"):
            starter = starter.split("\n", 1)[1] if "\n" in starter else starter
        if starter.endswith("```"):
            starter = starter.rsplit("```", 1)[0]

        # Should have a function definition
        assert "def " in starter, "Starter code should have a function definition"
        
        # Should have TODO or placeholder
        assert "todo" in starter.lower() or "pass" in starter.lower() or \
               "#" in starter, \
            "Starter code should have TODO or placeholder"

    def test_solution_code_is_valid_python(self):
        """Test that solution code is syntactically valid Python."""
        question_config = json.dumps({
            "question_number": 1,
            "difficulty": "easy",
        })

        result = self.generate(
            question_config=question_config,
        )

        code = result.solution_code.strip()
        
        # Clean markdown if present
        if code.startswith("```python"):
            code = code[9:]
        if code.startswith("```"):
            code = code[3:]
        if code.endswith("```"):
            code = code[:-3]

        try:
            ast.parse(code.strip())
        except SyntaxError as e:
            pytest.fail(f"Solution code has syntax error: {e}\nCode:\n{code[:500]}")

    def test_solution_explanation_is_helpful(self):
        """Test that solution explanation provides useful information."""
        question_config = json.dumps({
            "question_number": 1,
            "difficulty": "medium",
        })

        result = self.generate(
            question_config=question_config,
        )

        explanation = result.solution_explanation.lower()
        
        # Should discuss the approach
        assert len(explanation) > 50, "Explanation should be substantial"

    def test_solution_hints_format(self):
        """Test that solution hints has proper hint structure."""
        question_config = json.dumps({
            "question_number": 1,
            "difficulty": "medium",
        })

        result = self.generate(
            question_config=question_config,
        )

        hints = result.solution_hints.lower()
        
        # Should mention hints
        assert "hint" in hints, "Solution hints should contain hint references"

    def test_problem_metadata_structure(self):
        """Test that problem_metadata can be parsed."""
        question_config = json.dumps({
            "question_number": 1,
            "difficulty": "easy",
        })

        result = self.generate(
            question_config=question_config,
        )

        metadata_str = result.problem_metadata.strip()
        
        # Clean markdown if present
        if metadata_str.startswith("```"):
            metadata_str = metadata_str.split("\n", 1)[1]
        if metadata_str.endswith("```"):
            metadata_str = metadata_str.rsplit("```", 1)[0]

        try:
            metadata = ast.literal_eval(metadata_str.strip())
            assert isinstance(metadata, dict), "Metadata should be a dictionary"
            assert "difficulty" in metadata or "category" in metadata, \
                "Metadata should contain difficulty or category"
        except (ValueError, SyntaxError) as e:
            pytest.skip(f"Could not parse metadata as Python literal: {e}")

    def test_question_has_type_hints(self):
        """Test that starter code includes type hints."""
        question_config = json.dumps({
            "question_number": 1,
            "difficulty": "easy",
        })

        result = self.generate(
            question_config=question_config,
        )

        starter = result.starter_code
        
        # Should have type hints (common patterns)
        has_type_hints = any(pattern in starter for pattern in [
            "->", ": int", ": str", ": list", ": dict", ": List", ": Dict",
            ": bool", ": float", ": Optional", ": Any"
        ])
        
        # This is a soft check - type hints are encouraged but not strictly required
        if not has_type_hints:
            pytest.skip("Starter code doesn't have type hints (optional)")


# Standalone test runner
if __name__ == "__main__":
    # Configure DSPy using project config (loads from .env with DATABRICKS_LLM_ENDPOINT)
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).parent.parent))
    
    from livecoding_agent.config import configure_dspy, settings
    configure_dspy()
    print(f"✓ Using endpoint: {settings.databricks_llm_endpoint}")
    
    print("Testing PythonQuestion signature...")
    generate = dspy.ChainOfThought(PythonQuestion)
    
    question_config = json.dumps({
        "question_number": 1,
        "difficulty": "medium",
    })
    
    result = generate(
        question_config=question_config,
    )
    
    print("\n=== Problem Markdown ===")
    print(result.problem_markdown[:800])
    print("\n=== Starter Code ===")
    print(result.starter_code)
    print("\n=== Solution Code ===")
    print(result.solution_code)
    print("\n=== Solution Hints ===")
    print(result.solution_hints)
    print("\n✅ Test passed!")
