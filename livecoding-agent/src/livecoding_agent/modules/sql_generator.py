"""DSPy Module for SQL question and answer generation."""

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
    SQL_DIFFICULTY_MATRIX,
)
from ..signatures import SQLQuestion


class SQLGenerator(dspy.Module):
    """Generate SQL interview questions and answers.

    Uses the combined SQLQuestion signature which generates both
    the question and the solution in a single call.
    """

    def __init__(self) -> None:
        super().__init__()
        self.generate = dspy.ChainOfThought(SQLQuestion)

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
                }
            })
        
        return json.dumps(tables_list, indent=2)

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
        - ## Dataset Context
        - ## Requirements
        - ## Expected Output
        """
        result = {
            "problem_statement": "",
            "dataset_context": "",
            "requirements": "",
            "expected_output": "",
        }
        
        sections = re.split(r'##\s+', markdown)
        for section in sections:
            section = section.strip()
            if section.lower().startswith("problem statement"):
                result["problem_statement"] = section.split("\n", 1)[1].strip() if "\n" in section else ""
            elif section.lower().startswith("dataset context"):
                result["dataset_context"] = section.split("\n", 1)[1].strip() if "\n" in section else ""
            elif section.lower().startswith("requirements"):
                result["requirements"] = section.split("\n", 1)[1].strip() if "\n" in section else ""
            elif section.lower().startswith("expected output"):
                result["expected_output"] = section.split("\n", 1)[1].strip() if "\n" in section else ""
        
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
                # Extract content after the marker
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
            
            # Use ast.literal_eval for safe parsing
            return ast.literal_eval(cleaned)
        except (ValueError, SyntaxError):
            return {
                "difficulty": "easy",
                "concepts_to_test": [],
                "question_number": 1,
                "points": 20,
                "grading_criteria": "",
            }

    def _clean_sql_code(self, sql: str) -> str:
        """Clean SQL code output, removing markdown and magic commands."""
        cleaned = sql.strip()
        
        # Remove markdown code blocks
        if cleaned.startswith("```sql"):
            cleaned = cleaned[6:]
        if cleaned.startswith("```"):
            cleaned = cleaned[3:]
        if cleaned.endswith("```"):
            cleaned = cleaned[:-3]
        
        # Remove %sql magic if present (we'll add it back appropriately)
        lines = cleaned.strip().split("\n")
        cleaned_lines = []
        for line in lines:
            stripped = line.strip()
            # Skip %sql magic commands (with or without # MAGIC prefix)
            if stripped == "%sql" or stripped == "# MAGIC %sql":
                continue
            # Also remove # MAGIC prefix if present
            if stripped.startswith("# MAGIC "):
                line = stripped[8:]
            cleaned_lines.append(line)
        
        return "\n".join(cleaned_lines).strip()

    def _parse_question_metadata(self, metadata_str: str) -> dict:
        """Parse question_metadata JSON string for uniqueness tracking."""
        try:
            import json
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
        """Generate a complete SQL question-answer pair.

        Args:
            schema: Dataset schema
            difficulty: Difficulty configuration
            validation_error: Error from previous validation attempt (for retries)
            question_number: Question number
            previous_questions_metadata: List of metadata dicts from previously generated questions

        Returns:
            QuestionAnswer with question and answer
        """
        # Build inputs for the signature
        question_config = self._build_question_config(question_number, difficulty)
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
        
        # Build question text from parsed markdown
        question_text = problem_parts["problem_statement"]
        if problem_parts["requirements"]:
            question_text += f"\n\n**Requirements:**\n{problem_parts['requirements']}"
        
        # Get concepts from metadata or use difficulty matrix
        concepts = metadata.get("concepts_to_test", [])
        if not concepts:
            concepts = SQL_DIFFICULTY_MATRIX.get(difficulty.level.value, [])[:2]
        
        # Get points from metadata or difficulty config
        points = metadata.get("points", difficulty.points)
        
        # Store question_metadata in problem_metadata for tracking
        if question_metadata:
            metadata["_question_metadata"] = question_metadata
        
        # Fixed starter_code for SQL - no need for LLM to generate this
        starter_code = "-- TODO: Write your SQL query here"

        return QuestionAnswer(
            question_number=question_number,
            # Primary fields from signature
            problem_markdown=result.problem_markdown,
            starter_code=starter_code,
            answer_code=self._clean_sql_code(result.solution_sql),
            explanation=result.solution_explanation,
            solution_hints=result.solution_hints,
            problem_metadata=metadata,
            # Legacy fields for backward compatibility
            question_text=question_text,
            question_explanation=problem_parts.get("dataset_context", ""),
            expected_output=problem_parts.get("expected_output", ""),
            hint1=hint1,
            hint2=hint2,
            # Difficulty and scoring
            difficulty=difficulty.level,
            points=points,
            concepts_tested=concepts if isinstance(concepts, list) else [concepts],
            section="SQL",
        )
