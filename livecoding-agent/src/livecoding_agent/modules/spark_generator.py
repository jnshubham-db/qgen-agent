"""DSPy Module for Spark optimization question and answer generation."""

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
    SPARK_DIFFICULTY_MATRIX,
)
from ..signatures import SparkQuestion


class SparkGenerator(dspy.Module):
    """Generate Spark optimization interview questions and answers.

    Uses the combined SparkQuestion signature which generates both
    the question and the optimized solution in a single call.
    """

    def __init__(self) -> None:
        super().__init__()
        self.generate = dspy.ChainOfThought(SparkQuestion)

    def _schema_to_json(self, schema: DatasetSchema) -> str:
        """Convert DatasetSchema to JSON string for signature input.
        
        The signature expects a specific format with table_name as key.
        Supports both ColumnSchema objects and dicts for backward compatibility.
        """
        tables_list = []
        for t in schema.tables:
            # Build schema dict from columns
            schema_dict = {}
            first_col_name = None
            for col in t.columns:
                # Support both ColumnSchema objects and dicts
                if hasattr(col, 'name'):
                    col_name = col.name
                    col_type = col.type
                else:
                    col_name = col.get("name", "unknown")
                    col_type = col.get("type", "STRING")
                schema_dict[col_name] = col_type
                if first_col_name is None:
                    first_col_name = col_name
            
            tables_list.append({
                t.table_name: {
                    "schema": schema_dict,
                    "primary_keys": t.primary_keys if t.primary_keys else [first_col_name] if first_col_name else [],
                    "join_keys": t.join_keys if t.join_keys else [],
                    "dataset_path": f"/datasets/{t.table_name}",
                    "context": t.description,
                }
            })
        
        return json.dumps(tables_list, indent=2)

    def _build_question_config(
        self,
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
            "difficulty": difficulty_str,
        }
        return json.dumps(config)

    def _parse_problem_markdown(self, markdown: str) -> dict:
        """Parse the problem_markdown output into components.
        
        Expected sections:
        - ## Problem Statement
        - ## Dataset Context
        - ## Task
        - ## Constraints
        """
        result = {
            "problem_statement": "",
            "dataset_context": "",
            "task": "",
            "constraints": "",
        }
        
        sections = re.split(r'##\s+', markdown)
        for section in sections:
            section = section.strip()
            if section.lower().startswith("problem statement"):
                result["problem_statement"] = section.split("\n", 1)[1].strip() if "\n" in section else ""
            elif section.lower().startswith("dataset context"):
                result["dataset_context"] = section.split("\n", 1)[1].strip() if "\n" in section else ""
            elif section.lower().startswith("task"):
                result["task"] = section.split("\n", 1)[1].strip() if "\n" in section else ""
            elif section.lower().startswith("constraints"):
                result["constraints"] = section.split("\n", 1)[1].strip() if "\n" in section else ""
        
        return result

    def _parse_solution_hints(self, hints_markdown: str) -> tuple[str, str]:
        """Parse solution_hints markdown into hint1 and hint2."""
        hint1 = ""
        hint2 = ""
        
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
                "expected_optimizations": 5,
                "grading": [],
            }

    def _clean_spark_code(self, code: str) -> str:
        """Clean Spark code output, removing markdown formatting."""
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
        schema: DatasetSchema,
        difficulty: QuestionDifficulty,
        question_number: int = 1,
        validation_error: str = "",
        previous_questions_metadata: list = None,
    ) -> QuestionAnswer:
        """Generate a complete Spark optimization question-answer pair.

        Args:
            schema: Dataset schema
            difficulty: Difficulty configuration
            validation_error: Error from previous validation attempt (for retries)
            question_number: Question number
            previous_questions_metadata: List of metadata dicts from previously generated questions

        Returns:
            QuestionAnswer with inefficient code and optimized answer
        """
        # Build inputs for the signature
        question_config = self._build_question_config(difficulty)
        dataset_schema = self._schema_to_json(schema)
        
        # Format previous questions metadata as JSON string
        prev_metadata_json = json.dumps(previous_questions_metadata or [])

        # Generate question and answer in one call
        result = self.generate(
            question_config=question_config,
            dataset_schema=dataset_schema,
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
        if problem_parts["task"]:
            question_text += f"\n\n**Task:**\n{problem_parts['task']}"
        if problem_parts["constraints"]:
            question_text += f"\n\n**Constraints:**\n{problem_parts['constraints']}"
        
        # Get expected optimizations from metadata
        expected_optimizations = metadata.get("expected_optimizations", 5)
        
        # Build question explanation
        explanation = problem_parts.get("dataset_context", "")
        if expected_optimizations:
            explanation += f"\n\n**Note:** The below code is functional but has performance issues. Identify at least {expected_optimizations} optimizations."
        
        # Get optimization concepts from metadata or difficulty matrix
        grading = metadata.get("grading", [])
        if grading:
            concepts = [g.get("optimization_name", "") for g in grading if g.get("optimization_name")]
        else:
            concepts = SPARK_DIFFICULTY_MATRIX.get(difficulty.level.value, [])[:3]
        
        # Store question_metadata in problem_metadata for tracking
        if question_metadata:
            metadata["_question_metadata"] = question_metadata

        return QuestionAnswer(
            question_number=question_number,
            # Primary fields from signature
            problem_markdown=result.problem_markdown,
            starter_code=self._clean_spark_code(result.inefficient_code),
            answer_code=self._clean_spark_code(result.optimized_code),
            explanation=result.solution_explanation,
            solution_hints=result.solution_hints,
            problem_metadata=metadata,
            # Legacy fields for backward compatibility
            question_text=question_text,
            question_explanation=explanation,
            expected_output=None,
            hint1=hint1,
            hint2=hint2,
            # Difficulty and scoring
            difficulty=difficulty.level,
            points=difficulty.points,
            concepts_tested=concepts if concepts else ["optimization"],
            section="Spark",
        )
