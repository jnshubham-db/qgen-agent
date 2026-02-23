"""Databricks notebook exporter.

Generates Python source files with Databricks notebook markers.
Format matches the CUJ requirements with:
- dbutils widgets for dynamic dataset path
- Dataset saved as parquet files
- Proper markdown formatting
- Question notebook: problem_markdown → starter_code
- Answer notebook: problem_markdown → hints → solution → explanation
- Metadata CSV export for all questions

Also supports uploading notebooks to Databricks workspace after local generation.
"""

import base64
import csv
import json
from pathlib import Path
from typing import Optional

from ..config import settings
from ..models import DatasetSchema, NotebookOutput, QuestionAnswer, SectionOutput

# Default dataset path (can be overridden via config)
DEFAULT_DATASET_PATH = "/Workspace/Shared/livecoding_datasets"


class NotebookExporter:
    """Export questions and answers to Databricks notebook format.

    Generates Python source files with # COMMAND ---------- markers
    that Databricks recognizes as notebook cells.
    
    All notebooks use dbutils widgets for dynamic dataset path configuration.
    """

    NOTEBOOK_HEADER = "# Databricks notebook source"
    COMMAND_SEPARATOR = "# COMMAND ----------"
    DATASET_NOTEBOOK_NAME = "00_Dataset_Setup"

    def __init__(
        self, 
        output_dir: Optional[Path] = None,
        dataset_path: Optional[str] = None,
    ) -> None:
        """Initialize the exporter.

        Args:
            output_dir: Directory to write notebooks
            dataset_path: Workspace path for dataset storage
        """
        self.output_dir = Path(output_dir) if output_dir else Path(settings.output_dir)
        self.dataset_path = dataset_path or DEFAULT_DATASET_PATH

    def create_dataset_notebook(self, schema: DatasetSchema) -> NotebookOutput:
        """Create the dataset setup notebook.

        This notebook generates datasets and saves them as CSV files.
        Uses dbutils widgets for dynamic path configuration.
        Includes pip install for faker library required for data generation.

        Args:
            schema: Dataset schema with creation code

        Returns:
            NotebookOutput for dataset setup
        """
        cells = []

        # Install faker library (required for data generation)
        # pip_install = "%pip install faker"
        # cells.append(self._create_magic_cell(pip_install, title="Install Dependencies"))
        
        # # Restart Python after pip install
        # restart_python = "%restart_python"
        # cells.append(self._create_magic_cell(restart_python, title="Restart Python"))

        # Header with problem statement
        header_md = f"""# Databricks Coding Challenge - Dataset Setup
This notebook generates the interview datasets and saves them as CSV files.
Other notebooks will read from these CSV files using the configured path.
## Problem Statement
{schema.problem_statement}

## Tables Schema Description
"""
        # Add table descriptions
        for table in schema.tables:
            header_md += f"""
**{table.table_name} Table:**
"""
            for col in table.columns:
                # Support both ColumnSchema objects and dicts for backward compatibility
                if hasattr(col, 'name'):
                    col_name = col.name
                    col_type = col.type
                    col_desc = col.description
                else:
                    col_name = col.get("name", "unknown")
                    col_type = col.get("type", "STRING")
                    col_desc = col.get("description", "")
                header_md += f"- **{col_name}** ({col_type}): {col_desc}\n"

        cells.append(self._create_markdown_cell(header_md))

        # Widget setup for dataset path
        widget_code = f'''# Setup dataset path widget (can be overridden at runtime)
dbutils.widgets.text("dataset_path", "{self.dataset_path}")
dataset_path = dbutils.widgets.get("dataset_path")
print(f"Dataset path: {{dataset_path}}")'''
        cells.append(self._create_code_cell(widget_code, title="Configuration"))

        # Dataset creation code - the LLM-generated code already writes CSV per signature requirements
        if schema.creation_code:
            llm_code = schema.creation_code.strip('```python').strip('```')
            cells.append(self._create_code_cell(llm_code, title="Generate and Save Dataset"))

        # Verify data was saved (read back as CSV)
        verify_code = "# Verify the saved CSV files\n"
        for table in schema.tables:
            verify_code += f'''
# Read and display {table.table_name}
{table.table_name}_df = spark.read.csv(f"{{dataset_path}}/{table.table_name}", header=True, inferSchema=True)
print(f"{table.table_name}: {{{table.table_name}_df.count()}} rows")
{table.table_name}_df.display()
'''
        cells.append(self._create_code_cell(verify_code, title="Verify Saved Data"))

        content = self._build_notebook_content(cells)

        return NotebookOutput(
            filename=f"{self.DATASET_NOTEBOOK_NAME}.py",
            content=content,
            section="Dataset",
            is_answer=False,
        )

    def create_questions_notebook(
        self,
        section: SectionOutput,
        section_number: str,
        include_run_command: bool = True,
        schema: Optional[DatasetSchema] = None,
    ) -> NotebookOutput:
        """Create a questions-only notebook.

        Args:
            section: Section with questions
            section_number: Number prefix for filename (e.g., "01")
            schema: Optional dataset schema for loading data

        Returns:
            NotebookOutput with questions notebook
        """
        cells = []

        # Header
        title = section.section_name.capitalize()
        header_md = f"""# Databricks Coding Challenge - {section.section_name}
### Note: {self._get_section_note(section.section_name)}
"""
        cells.append(self._create_markdown_cell(header_md))

        # Dataset path widget and data loading (replaces %run)
        if include_run_command and section.section_name in ["SQL", "Spark", "Optimization"] and schema and schema.tables:
            load_code = f'''# Dataset path configuration
dbutils.widgets.text("dataset_path", "{self.dataset_path}")
dataset_path = dbutils.widgets.get("dataset_path")
print(f"Loading data from: {{dataset_path}}")
'''

            for table in schema.tables:
                # Read CSV files with header and infer schema
                load_code += f'''
# Load {table.table_name} from CSV
{table.table_name}_df = spark.read.csv(f"{{dataset_path}}/{table.table_name}", header=True, inferSchema=True)
'''
                # Create temp views for SQL section so queries can reference table names directly
                if section.section_name == "SQL":
                    load_code += f'{table.table_name}_df.createOrReplaceTempView("{table.table_name}")\n'
                load_code += f'print(f"{table.table_name}: {{{table.table_name}_df.count()}} rows loaded")\n'
            
            cells.append(self._create_code_cell(load_code, title="Setup - Load Dataset"))

        # Questions
        for qa in section.questions:
            # Question header with points and problem_markdown
            q_header = f"""### Question {qa.question_number} ({qa.points} points)

"""
            # Use problem_markdown if available, otherwise fall back to legacy fields
            if qa.problem_markdown:
                q_header += qa.problem_markdown
            else:
                q_header += qa.question_text
                if qa.question_explanation:
                    q_header += f"\n\n{qa.question_explanation}"
                if qa.expected_output:
                    q_header += f"\n\n{qa.expected_output}"

            cells.append(self._create_markdown_cell(q_header))

            # Starter code cell
            starter = qa.starter_code if qa.starter_code else self._get_default_starter(section.section_name)
            cells.append(self._create_code_cell(starter, title="Your Code", is_sql=(section.section_name == "SQL")))

        content = self._build_notebook_content(cells)

        return NotebookOutput(
            filename=f"{section_number}_{section.section_name}.py",
            content=content,
            section=section.section_name,
            is_answer=False,
        )

    def create_answers_notebook(
        self,
        section: SectionOutput,
        section_number: str,
        include_run_command: bool = True,
        schema: Optional[DatasetSchema] = None,
    ) -> NotebookOutput:
        """Create an answers notebook with solutions and hints.

        Args:
            section: Section with questions and answers
            section_number: Number prefix for filename
            include_run_command: Whether to include %run for dataset
            schema: Optional dataset schema for loading data

        Returns:
            NotebookOutput with answers notebook
        """
        cells = []

        # Header
        title = section.section_name.capitalize()
        header_md = f"""# Databricks Coding Challenge - {title} (Solutions)
### Note: {self._get_section_note(section.section_name)}

**This is the answer key for interviewers.**
"""
        cells.append(self._create_markdown_cell(header_md))

        # Dataset path widget and data loading (replaces %run)
        if include_run_command and section.section_name in ["SQL", "Spark", "Optimization"] and schema and schema.tables:
            load_code = f'''# Dataset path configuration
dbutils.widgets.text("dataset_path", "{self.dataset_path}")
dataset_path = dbutils.widgets.get("dataset_path")
print(f"Loading data from: {{dataset_path}}")
'''
            for table in schema.tables:
                # Read CSV files with header and infer schema
                load_code += f'''
# Load {table.table_name} from CSV
{table.table_name}_df = spark.read.csv(f"{{dataset_path}}/{table.table_name}", header=True, inferSchema=True)
'''
                # Create temp views for SQL section so queries can reference table names directly
                if section.section_name == "SQL":
                    load_code += f'{table.table_name}_df.createOrReplaceTempView("{table.table_name}")\n'
                load_code += f'print(f"{table.table_name}: {{{table.table_name}_df.count()}} rows loaded")\n'
            cells.append(self._create_code_cell(load_code, title="Setup - Load Dataset"))

        # Questions and Answers - Structure per CUJ:
        # 1. Problem statement (problem_markdown)
        # 2. Hints for interviewer (solution_hints) - BEFORE the answer
        # 3. Solution code (answer_code)
        # 4. Solution explanation (explanation)
        for qa in section.questions:
            # 1. Question header with problem_markdown
            q_header = f"""### Question {qa.question_number} ({qa.points} points)

"""
            # Use problem_markdown if available, otherwise fall back to legacy fields
            if qa.problem_markdown:
                q_header += qa.problem_markdown
            else:
                q_header += qa.question_text
                if qa.question_explanation:
                    q_header += f"\n\n{qa.question_explanation}"
                if qa.expected_output:
                    q_header += f"\n\n{qa.expected_output}"

            cells.append(self._create_markdown_cell(q_header))

            # 2. Hints for interviewer (BEFORE the answer per CUJ)
            if qa.solution_hints:
                # Use the raw solution_hints markdown from signature
                hints_md = f"""### Hints for Interviewer

{qa.solution_hints}
"""
                cells.append(self._create_markdown_cell(hints_md))
            elif qa.hint1 or qa.hint2:
                # Fall back to parsed hints
                hints_md = """### Hints for Interviewer

"""
                if qa.hint1:
                    hints_md += f"**Hint 1:** {qa.hint1}\n\n"
                if qa.hint2:
                    hints_md += f"**Hint 2:** {qa.hint2}\n"
                cells.append(self._create_markdown_cell(hints_md))

            # 3. Solution code
            cells.append(self._create_code_cell(qa.answer_code, title="Solution", is_sql=(section.section_name == "SQL")))

            # 4. Solution explanation (AFTER the answer per CUJ)
            if qa.explanation:
                cells.append(self._create_markdown_cell(f"### Solution Explanation\n\n{qa.explanation}"))

        content = self._build_notebook_content(cells)

        return NotebookOutput(
            filename=f"{section_number}_{section.section_name}_Solution.py",
            content=content,
            section=section.section_name,
            is_answer=True,
        )

    def export_section(
        self,
        section_output: SectionOutput,
        schema: Optional[DatasetSchema] = None,
        include_answer: bool = True,
        for_validation: bool = False,
    ) -> list[NotebookOutput]:
        """Export a single section to notebooks.

        Used for validation - exports just one section's notebooks.

        Args:
            section_output: The section to export
            schema: Optional dataset schema for context
            include_answer: Whether to include answer notebook
            for_validation: If True, skip data loading (standalone validation)

        Returns:
            List of NotebookOutput objects (questions and optionally answers)
        """
        notebooks = []

        # Determine section number based on name
        section_numbers = {"SQL": "01", "Python": "02", "Spark": "03", "Optimization": "03"}
        section_number = section_numbers.get(section_output.section_name, "01")

        # For validation, don't include data loading (data already exists)
        # For normal export, include data loading for SQL and Spark
        if for_validation:
            include_run = False
        else:
            include_run = section_output.section_name not in ["Python"]
            
        questions_nb = self.create_questions_notebook(
            section_output, section_number, 
            include_run_command=include_run,
            schema=schema,
        )
        notebooks.append(questions_nb)

        # Answers notebook
        if include_answer:
            answers_nb = self.create_answers_notebook(
                section_output, section_number, 
                include_run_command=include_run,
                schema=schema,
            )
            notebooks.append(answers_nb)

        return notebooks

    def export_all(
        self,
        schema: DatasetSchema,
        sql_output: SectionOutput,
        python_output: SectionOutput,
        spark_output: SectionOutput,
    ) -> tuple[list[NotebookOutput], str]:
        """Export all notebooks and generate metadata CSV.

        Args:
            schema: Dataset schema
            sql_output: SQL section output
            python_output: Python section output
            spark_output: Spark section output

        Returns:
            Tuple of (list of NotebookOutput objects, metadata CSV content)
        """
        notebooks = []

        # Dataset notebook
        dataset_nb = self.create_dataset_notebook(schema)
        notebooks.append(dataset_nb)

        # SQL notebooks (pass schema for data loading)
        sql_questions = self.create_questions_notebook(sql_output, "01", schema=schema)
        sql_answers = self.create_answers_notebook(sql_output, "01", schema=schema)
        notebooks.extend([sql_questions, sql_answers])

        # Python notebooks (no data loading needed)
        python_questions = self.create_questions_notebook(
            python_output, "02", include_run_command=False
        )
        python_answers = self.create_answers_notebook(
            python_output, "02", include_run_command=False
        )
        notebooks.extend([python_questions, python_answers])

        # Spark notebooks (named Optimization to match samples)
        spark_output_copy = SectionOutput(
            section_name="Optimization",
            questions=spark_output.questions,
            validation_passed=spark_output.validation_passed,
            retry_count=spark_output.retry_count,
        )
        spark_questions = self.create_questions_notebook(spark_output_copy, "03", schema=schema)
        spark_answers = self.create_answers_notebook(spark_output_copy, "03", schema=schema)
        notebooks.extend([spark_questions, spark_answers])

        # Generate metadata CSV (legacy) and rubric JSON
        metadata_csv = self.create_metadata_csv(sql_output, python_output, spark_output)
        rubric_json = self.create_rubric_json(sql_output, python_output, spark_output)

        return notebooks, metadata_csv, rubric_json
    
    def export_and_write_all(
        self,
        schema: DatasetSchema,
        sql_output: SectionOutput,
        python_output: SectionOutput,
        spark_output: SectionOutput,
    ) -> list[Path]:
        """Export all notebooks and write to disk with domain folder.

        Args:
            schema: Dataset schema
            sql_output: SQL section output
            python_output: Python section output
            spark_output: Spark section output

        Returns:
            List of paths to written files
        """
        # Get domain from schema
        domain = schema.domain or "default"
        
        notebooks, metadata_csv, rubric_json = self.export_all(
            schema, sql_output, python_output, spark_output
        )
        
        return self.write_notebooks(
            notebooks, domain=domain, metadata_csv=metadata_csv, rubric_json=rubric_json,
        )

    def create_metadata_csv(
        self,
        sql_output: SectionOutput,
        python_output: SectionOutput,
        spark_output: SectionOutput,
    ) -> str:
        """Create a CSV containing metadata for all questions.

        Args:
            sql_output: SQL section output
            python_output: Python section output
            spark_output: Spark section output

        Returns:
            CSV content as string
        """
        rows = []
        
        # Common headers for all sections
        common_headers = [
            "section",
            "question_number",
            "difficulty",
            "points",
            "concepts_tested",
        ]
        
        # Additional headers that may vary by section
        additional_headers = [
            "category",  # Python
            "expected_optimizations",  # Spark
            "grading_criteria",
        ]
        
        all_headers = common_headers + additional_headers
        
        # Process all questions from all sections
        for section_output in [sql_output, python_output, spark_output]:
            for qa in section_output.questions:
                row = {
                    "section": qa.section or section_output.section_name,
                    "question_number": qa.question_number,
                    "difficulty": qa.difficulty.value if qa.difficulty else "",
                    "points": qa.points,
                    "concepts_tested": ", ".join(qa.concepts_tested) if qa.concepts_tested else "",
                }
                
                # Add metadata fields if available
                if qa.problem_metadata:
                    metadata = qa.problem_metadata
                    row["category"] = metadata.get("category", "")
                    row["expected_optimizations"] = metadata.get("expected_optimizations", "")
                    row["grading_criteria"] = metadata.get("grading_criteria", "")
                else:
                    row["category"] = ""
                    row["expected_optimizations"] = ""
                    row["grading_criteria"] = ""
                
                rows.append(row)
        
        # Generate CSV content
        import io
        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=all_headers)
        writer.writeheader()
        writer.writerows(rows)
        
        return output.getvalue()

    def create_section_metadata_csv(self, section_output: SectionOutput) -> str:
        """Create a CSV containing metadata for a single section.

        Args:
            section_output: Section output (SQL, Python, or Spark)

        Returns:
            CSV content as string
        """
        rows = []
        
        # Common headers for all sections
        common_headers = [
            "section",
            "question_number",
            "difficulty",
            "points",
            "concepts_tested",
        ]
        
        # Additional headers that may vary by section
        additional_headers = [
            "category",  # Python
            "expected_optimizations",  # Spark
            "grading_criteria",
        ]
        
        all_headers = common_headers + additional_headers
        
        for qa in section_output.questions:
            row = {
                "section": qa.section or section_output.section_name,
                "question_number": qa.question_number,
                "difficulty": qa.difficulty.value if qa.difficulty else "",
                "points": qa.points,
                "concepts_tested": ", ".join(qa.concepts_tested) if qa.concepts_tested else "",
            }
            
            # Add metadata fields if available
            if qa.problem_metadata:
                metadata = qa.problem_metadata
                row["category"] = metadata.get("category", "")
                row["expected_optimizations"] = metadata.get("expected_optimizations", "")
                row["grading_criteria"] = metadata.get("grading_criteria", "")
            else:
                row["category"] = ""
                row["expected_optimizations"] = ""
                row["grading_criteria"] = ""
            
            rows.append(row)
        
        # Generate CSV content
        import io
        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=all_headers)
        writer.writeheader()
        writer.writerows(rows)
        
        return output.getvalue()

    @staticmethod
    def _build_grading_criteria(qa: QuestionAnswer) -> dict:
        """Build a standardised Grading Criteria dict for one question.

        Target format:
            { "Summary": "...", "Partial_marking": [{ "points": N, "summary": "..." }] }

        Handles three sources:
        - SQL/Python: problem_metadata["grading_criteria"] may already be a dict
          with Summary/Partial_marking, or a plain string.
        - Spark: problem_metadata["grading"] is a list of optimisation objects.
        """
        metadata = qa.problem_metadata or {}

        # --- SQL / Python path ---
        gc = metadata.get("grading_criteria")
        if gc is not None:
            if isinstance(gc, dict):
                return {
                    "Summary": gc.get("Summary", gc.get("summary", "")),
                    "Partial_marking": gc.get("Partial_marking", gc.get("partial_marking", [])),
                }
            return {"Summary": str(gc), "Partial_marking": []}

        # --- Spark path ---
        grading = metadata.get("grading")
        if isinstance(grading, list) and grading:
            summary_parts = [g.get("optimization_name", "") for g in grading if g.get("optimization_name")]
            partial = [
                {
                    "points": g.get("optimization_points", 0),
                    "summary": g.get("optimization_grading_criteria", g.get("optimization_name", "")),
                }
                for g in grading
            ]
            return {
                "Summary": "; ".join(summary_parts) if summary_parts else "Spark optimisations",
                "Partial_marking": partial,
            }

        return {"Summary": "", "Partial_marking": []}

    def create_section_rubric_json(self, section_output: SectionOutput) -> dict:
        """Create rubric JSON dict for a single section.

        Returns dict mapping question number (str) -> rubric entry.
        """
        section: dict[str, dict] = {}
        section_name = section_output.section_name
        if section_name == "Optimization":
            section_name = "Spark"

        for qa in section_output.questions:
            section[str(qa.question_number)] = {
                "Points": qa.points,
                "Grading Criteria": self._build_grading_criteria(qa),
            }
        return section

    def create_rubric_json(
        self,
        sql_output: SectionOutput,
        python_output: SectionOutput,
        spark_output: SectionOutput,
    ) -> str:
        """Create the full rubric JSON string for all sections.

        Returns JSON string in the same format as evaluation rubric sets.
        """
        rubric: dict[str, dict] = {}
        for section_output, name in [
            (sql_output, "SQL"),
            (python_output, "Python"),
            (spark_output, "Spark"),
        ]:
            rubric[name] = self.create_section_rubric_json(section_output)
        return json.dumps(rubric, indent=4)

    def write_notebooks(
        self,
        notebooks: list[NotebookOutput],
        domain: str = "",
        metadata_csv: str = "",
        rubric_json: str = "",
    ) -> list[Path]:
        """Write notebooks to disk.

        Args:
            notebooks: List of notebooks to write
            domain: Optional domain name for folder organization
            metadata_csv: Optional CSV content for metadata (legacy)
            rubric_json: Optional rubric JSON content

        Returns:
            List of paths to written files
        """
        # Create output directory with domain subfolder if provided
        if domain:
            output_base = self.output_dir / domain
        else:
            output_base = self.output_dir
            
        output_base.mkdir(parents=True, exist_ok=True)

        # Create Solutions subdirectory
        solutions_dir = output_base / "Solutions"
        solutions_dir.mkdir(exist_ok=True)

        paths = []
        for nb in notebooks:
            if nb.is_answer:
                path = solutions_dir / nb.filename
            else:
                path = output_base / nb.filename
            path.write_text(nb.content)
            paths.append(path)

        # Write metadata CSV if provided (legacy)
        if metadata_csv:
            csv_path = output_base / "questions_metadata.csv"
            csv_path.write_text(metadata_csv)
            paths.append(csv_path)

        # Write rubric JSON if provided
        if rubric_json:
            rubric_filename = f"{domain}_rubric.json" if domain else "rubric.json"
            json_path = output_base / rubric_filename
            json_path.write_text(rubric_json)
            paths.append(json_path)

        return paths

    def _create_markdown_cell(self, content: str) -> str:
        """Create a markdown cell."""
        lines = content.rstrip().split("\n")
        magic_lines = ["# MAGIC %md", "# MAGIC"]
        for line in lines:
            magic_lines.append(f"# MAGIC {line}")
        return "\n".join(magic_lines)

    def _create_code_cell(self, content: str, title: str = "", is_sql: bool = False) -> str:
        """Create a code cell."""
        if is_sql:
            lines = content.rstrip().split("\n")
            result = ["# MAGIC %sql"]
            for line in lines:
                result.append(f"# MAGIC {line}")
            if title:
                result.insert(0, f"# DBTITLE 1,{title}")
            return "\n".join(result)
        else:
            return f"# DBTITLE 1,{title}\n\n" + content.rstrip() if title else content.rstrip()

    def _create_magic_cell(self, magic_command: str, title: str = "") -> str:
        """Create a cell with a magic command (e.g., %pip, %restart_python).
        
        Args:
            magic_command: The magic command (e.g., "%pip install faker")
            title: Optional title for the cell
            
        Returns:
            Formatted cell content
        """
        result = []
        if title:
            result.append(f"# DBTITLE 1,{title}")
        result.append(f"# MAGIC {magic_command}")
        return "\n".join(result)

    def _build_notebook_content(self, cells: list[str]) -> str:
        """Build the complete notebook content from cells."""
        parts = [self.NOTEBOOK_HEADER]

        for cell in cells:
            parts.append(cell)
            parts.append(self.COMMAND_SEPARATOR)

        return "\n\n".join(parts)

    def _get_default_starter(self, section_name: str) -> str:
        """Get default starter code for a section."""
        starters = {
            "SQL": "-- Write your SQL query here\n\n",
            "Python": "# Write your code here\n\n",
            "Spark": "# Write your optimized code here\n\n",
            "Optimization": "# Write your optimized code here\n\n",
        }
        return starters.get(section_name, "# Code here\n")
    def _get_section_note(self, section_name: str) -> str:
        """Get the note/instruction for a section."""
        notes = {
            "SQL": "All questions should be done using SQL language",
            "Python": "All questions should be done using Python",
            "Spark": "Optimize the given PySpark code for better performance",
            "Optimization": "Optimize the given PySpark code for better performance",
        }
        return notes.get(section_name, "")

    def upload_to_databricks(
        self,
        notebooks: list[NotebookOutput],
        databricks_path: str,
        domain: str = "",
        metadata_csv: str = "",
        rubric_json: str = "",
    ) -> list[str]:
        """Upload notebooks to Databricks workspace.

        Args:
            notebooks: List of notebooks to upload
            databricks_path: Databricks workspace path (e.g., /Workspace/Shared/livecoding_agent/output)
            domain: Optional domain name for folder organization
            metadata_csv: Optional CSV content for metadata (legacy)
            rubric_json: Optional rubric JSON content

        Returns:
            List of Databricks workspace paths where notebooks were uploaded
        """
        from databricks.sdk.service.workspace import ImportFormat, Language

        from ..config import get_workspace_client
        from ..logger import log_debug, log_info

        client = get_workspace_client()

        # Create base path with domain subfolder if provided
        if domain:
            base_path = f"{databricks_path.rstrip('/')}/{domain}"
        else:
            base_path = databricks_path.rstrip("/")

        solutions_path = f"{base_path}/Solutions"

        # Create directories
        try:
            client.workspace.mkdirs(base_path)
            log_debug(f"Created workspace directory: {base_path}")
        except Exception:
            pass  # Directory may already exist

        try:
            client.workspace.mkdirs(solutions_path)
            log_debug(f"Created workspace directory: {solutions_path}")
        except Exception:
            pass  # Directory may already exist

        uploaded_paths = []

        for nb in notebooks:
            # Determine target path based on whether it's an answer notebook
            if nb.is_answer:
                notebook_path = f"{solutions_path}/{nb.filename}"
            else:
                notebook_path = f"{base_path}/{nb.filename}"

            # Remove .py extension for Databricks import (it adds it automatically)
            if notebook_path.endswith(".py"):
                notebook_path = notebook_path[:-3]

            # Encode content as base64
            content_bytes = nb.content.encode("utf-8")
            content_b64 = base64.b64encode(content_bytes).decode("utf-8")

            # Import the notebook
            client.workspace.import_(
                path=notebook_path,
                format=ImportFormat.SOURCE,
                language=Language.PYTHON,
                content=content_b64,
                overwrite=True,
            )

            uploaded_paths.append(notebook_path)
            log_debug(f"Uploaded notebook to: {notebook_path}")

        # Upload metadata CSV if provided
        if metadata_csv:
            csv_path = f"{base_path}/questions_metadata.csv"
            csv_bytes = metadata_csv.encode("utf-8")
            csv_b64 = base64.b64encode(csv_bytes).decode("utf-8")

            client.workspace.import_(
                path=csv_path,
                format=ImportFormat.AUTO,
                content=csv_b64,
                overwrite=True,
            )
            uploaded_paths.append(csv_path)
            log_debug(f"Uploaded metadata CSV to: {csv_path}")

        # Upload rubric JSON if provided (named {domain}_rubric.json)
        rubric_workspace_path = ""
        if rubric_json:
            rubric_filename = f"{domain}_rubric.json" if domain else "rubric.json"
            rubric_workspace_path = f"{base_path}/{rubric_filename}"
            json_bytes = rubric_json.encode("utf-8")
            json_b64 = base64.b64encode(json_bytes).decode("utf-8")

            client.workspace.import_(
                path=rubric_workspace_path,
                format=ImportFormat.AUTO,
                content=json_b64,
                overwrite=True,
            )
            uploaded_paths.append(rubric_workspace_path)
            log_debug(f"Uploaded rubric JSON to: {rubric_workspace_path}")

        log_info(f"📤 Uploaded {len(uploaded_paths)} files to Databricks workspace: {base_path}")
        
        # Emit notebook generated events with workspace URLs
        try:
            from ..streaming import EventType, get_emitter
            from ..config import get_workspace_client
            
            emitter = get_emitter()
            ws_client = get_workspace_client()
            host = ws_client.config.host.rstrip("/") if ws_client.config.host else ""
            
            for nb, path in zip(notebooks, uploaded_paths[:len(notebooks)]):
                workspace_url = f"{host}/#workspace{path}" if host else None
                
                emitter.emit_notebook_generated(
                    filename=nb.filename,
                    is_solution=nb.is_answer,
                    workspace_path=path,
                    workspace_url=workspace_url,
                )

            # Emit rubric location event
            if rubric_workspace_path:
                rubric_url = f"{host}/#workspace{rubric_workspace_path}" if host else None
                rubric_fname = rubric_workspace_path.rsplit("/", 1)[-1]
                emitter.emit(
                    EventType.STATUS,
                    node_name="export_notebooks",
                    content=f"Rubric saved: {rubric_fname}",
                    rubric_workspace_path=rubric_workspace_path,
                    rubric_url=rubric_url,
                    rubric_filename=rubric_fname,
                )
        except Exception as e:
            log_debug(f"Failed to emit notebook events: {e}")
        
        return uploaded_paths