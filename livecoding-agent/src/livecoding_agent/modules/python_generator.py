"""DSPy Module for Python question and answer generation."""

import ast
import json
import re
from typing import Optional

import dspy

from ..models import (
    DatasetSchema,
    Difficulty,
    QuestionAnswer,
    QuestionDifficulty,
    PYTHON_DIFFICULTY_MATRIX,
)
from ..signatures import PythonQuestion


class PythonGenerator(dspy.Module):
    """Generate Python interview questions and answers.

    Uses the combined PythonQuestion signature which generates both
    the question and the solution in a single call.
    """

    def __init__(self) -> None:
        super().__init__()
        self.generate = dspy.ChainOfThought(PythonQuestion)

    def _build_question_config(
        self,
        question_number: int,
        difficulty: QuestionDifficulty,
    ) -> str:
        """Build question_config JSON for the signature."""
        # Map Difficulty enum to string
        difficulty_str = difficulty.level.value.replace("level", "")
        if difficulty_str == "1":
            difficulty_str = "easy"
        elif difficulty_str == "2":
            difficulty_str = "medium"
        else:
            difficulty_str = "hard"
        
        config = {
            "question_number": question_number,
            "difficulty": difficulty_str,
        }
        return json.dumps(config)

    def _parse_problem_markdown(self, markdown: str) -> dict:
        """Parse the problem_markdown output into components.
        
        Expected sections:
        - ## Problem Statement
        - ## Constraints & Edge Cases
        - ## Example
        """
        result = {
            "problem_statement": "",
            "constraints": "",
            "example": "",
        }
        
        sections = re.split(r'##\s+', markdown)
        for section in sections:
            section = section.strip()
            if section.lower().startswith("problem statement"):
                result["problem_statement"] = section.split("\n", 1)[1].strip() if "\n" in section else ""
            elif section.lower().startswith("constraints") or section.lower().startswith("edge cases"):
                result["constraints"] = section.split("\n", 1)[1].strip() if "\n" in section else ""
            elif section.lower().startswith("example"):
                result["example"] = section.split("\n", 1)[1].strip() if "\n" in section else ""
        
        return result

    def _parse_solution_hints(self, hints_markdown: str) -> tuple[str, str]:
        """Parse solution_hints markdown into hint1 and hint2."""
        hint1 = ""
        hint2 = ""
        
        # Look for hint patterns
        lines = hints_markdown.split("\n")
        current_hint = None
        
        for line in lines:
            line_lower = line.lower().strip()
            if "hint 1" in line_lower or line_lower.startswith("- hint 1"):
                current_hint = 1
                if ":" in line:
                    hint1 = line.split(":", 1)[1].strip()
            elif "hint 2" in line_lower or line_lower.startswith("- hint 2"):
                current_hint = 2
                if ":" in line:
                    hint2 = line.split(":", 1)[1].strip()
            elif current_hint == 1 and line.strip() and not line.startswith("#"):
                hint1 += " " + line.strip()
            elif current_hint == 2 and line.strip() and not line.startswith("#"):
                hint2 += " " + line.strip()
        
        return hint1.strip(), hint2.strip()

    def _parse_problem_metadata(self, metadata_str: str) -> dict:
        """Parse problem_metadata from Python dict literal string."""
        try:
            # Clean up potential formatting issues
            cleaned = metadata_str.strip()
            if cleaned.startswith("```python"):
                cleaned = cleaned[9:]
            if cleaned.startswith("```"):
                cleaned = cleaned[3:]
            if cleaned.endswith("```"):
                cleaned = cleaned[:-3]
            cleaned = cleaned.strip()
            
            return ast.literal_eval(cleaned)
        except (ValueError, SyntaxError):
            return {
                "difficulty": "easy",
                "category": "general",
                "question_number": 1,
                "points": 30,
                "grading_criteria": "",
            }

    def _clean_python_code(self, code: str) -> str:
        """Clean Python code output, removing markdown formatting."""
        cleaned = code.strip()
        
        # Remove markdown code blocks
        if cleaned.startswith("```python"):
            cleaned = cleaned[9:]
        if cleaned.startswith("```"):
            cleaned = cleaned[3:]
        if cleaned.endswith("```"):
            cleaned = cleaned[:-3]
        
        return cleaned.strip()

    def _parse_question_metadata(self, metadata_str: str) -> dict:
        """Parse question_metadata JSON string for uniqueness tracking."""
        try:
            cleaned = metadata_str.strip()
            # Remove markdown code blocks if present
            if cleaned.startswith("```json"):
                cleaned = cleaned[7:]
            if cleaned.startswith("```"):
                cleaned = cleaned[3:]
            if cleaned.endswith("```"):
                cleaned = cleaned[:-3]
            cleaned = cleaned.strip()
            
            return json.loads(cleaned)
        except (ValueError, json.JSONDecodeError):
            return {}

    def forward(
        self,
        difficulty: QuestionDifficulty,
        question_number: int = 1,
        use_dataset: bool = False,
        schema: Optional[DatasetSchema] = None,
        validation_error: str = "",
        previous_questions_metadata: list = None,
    ) -> QuestionAnswer:
        """Generate a complete Python question-answer pair.

        Args:
            difficulty: Difficulty configuration
            question_number: Question number
            use_dataset: Whether to use dataset for question (not used with new signature)
            schema: Dataset schema (not used with new signature)
            validation_error: Error from previous validation attempt (for retries)
            previous_questions_metadata: List of metadata dicts from previously generated questions

        Returns:
            QuestionAnswer with question and answer
        """
        # Build inputs for the signature
        question_config = self._build_question_config(question_number, difficulty)
        
        # Format previous questions metadata as JSON string
        prev_metadata_json = json.dumps(previous_questions_metadata or [])

        # Generate question and answer in one call
        # Note: validation_error is available for future use if needed for retry logic
        result = self.generate(
            question_config=question_config,
            previous_questions_metadata=prev_metadata_json,
        )

        # Parse the outputs
        problem_parts = self._parse_problem_markdown(result.problem_markdown)
        hint1, hint2 = self._parse_solution_hints(result.solution_hints)
        metadata = self._parse_problem_metadata(result.problem_metadata)
        
        # Parse question metadata for uniqueness tracking
        question_metadata = {}
        if hasattr(result, 'question_metadata') and result.question_metadata:
            question_metadata = self._parse_question_metadata(result.question_metadata)
        
        # Build question text
        question_text = problem_parts["problem_statement"]
        if problem_parts["constraints"]:
            question_text += f"\n\n**Constraints & Edge Cases:**\n{problem_parts['constraints']}"
        
        # Get category/concepts from metadata
        category = metadata.get("category", "")
        concepts = [category] if category else PYTHON_DIFFICULTY_MATRIX.get(difficulty.level.value, [])[:2]
        
        # Get points from metadata or difficulty config
        points = metadata.get("points", difficulty.points)
        
        # Store question_metadata in problem_metadata for tracking
        if question_metadata:
            metadata["_question_metadata"] = question_metadata

        return QuestionAnswer(
            question_number=question_number,
            # Primary fields from signature
            problem_markdown=result.problem_markdown,
            starter_code=self._clean_python_code(result.starter_code),
            answer_code=self._clean_python_code(result.solution_code),
            explanation=result.solution_explanation,
            solution_hints=result.solution_hints,
            problem_metadata=metadata,
            # Legacy fields for backward compatibility
            question_text=question_text,
            question_explanation=problem_parts.get("constraints", ""),
            expected_output=problem_parts.get("example", ""),
            hint1=hint1,
            hint2=hint2,
            # Difficulty and scoring
            difficulty=difficulty.level,
            points=points,
            concepts_tested=concepts if isinstance(concepts, list) else [concepts],
            section="Python",
        )
