"""End-to-end tests for the full pipeline.

These tests validate the complete workflow from configuration
to notebook output.

Run with: pytest tests/e2e/ -v -m integration
"""

import os
import tempfile
from pathlib import Path

import pytest

pytestmark = pytest.mark.integration


class TestFullPipelineExport:
    """Test full pipeline export functionality."""

    @pytest.fixture
    def temp_output_dir(self):
        """Create a temporary directory for output."""
        with tempfile.TemporaryDirectory() as tmpdir:
            yield Path(tmpdir)

    def test_export_all_creates_notebooks(
        self,
        dspy_configured,
        sample_dataset_schema,
        temp_output_dir,
    ):
        """Test export_all creates all expected notebooks."""
        from livecoding_agent.notebook import NotebookExporter
        from livecoding_agent.models import SectionOutput, QuestionAnswer, Difficulty
        
        # Create sample section outputs
        sql_qa = QuestionAnswer(
            question_number=1,
            problem_markdown="SQL Problem",
            starter_code="-- TODO",
            answer_code="SELECT 1",
            explanation="Simple select",
            solution_hints="## Hints\n- Hint 1",
            problem_metadata={"difficulty": "easy"},
            question_text="SQL Test",
            difficulty=Difficulty.LEVEL1,
            points=20,
            concepts_tested=["SELECT"],
            section="SQL",
        )
        
        python_qa = QuestionAnswer(
            question_number=1,
            problem_markdown="Python Problem",
            starter_code="def solve(): pass",
            answer_code="def solve(): return 1",
            explanation="Return 1",
            solution_hints="## Hints",
            problem_metadata={"category": "simple"},
            question_text="Python Test",
            difficulty=Difficulty.LEVEL1,
            points=30,
            concepts_tested=["functions"],
            section="Python",
        )
        
        spark_qa = QuestionAnswer(
            question_number=1,
            problem_markdown="Spark Problem",
            starter_code="df.collect()",
            answer_code="df.take(10)",
            explanation="Limit data",
            solution_hints="## Hints",
            problem_metadata={"expected_optimizations": 1},
            question_text="Spark Test",
            difficulty=Difficulty.LEVEL1,
            points=100,
            concepts_tested=["optimization"],
            section="Spark",
        )
        
        sql_output = SectionOutput(
            section_name="SQL",
            questions=[sql_qa],
            validation_passed=True,
            retry_count=0,
        )
        
        python_output = SectionOutput(
            section_name="Python",
            questions=[python_qa],
            validation_passed=True,
            retry_count=0,
        )
        
        spark_output = SectionOutput(
            section_name="Spark",
            questions=[spark_qa],
            validation_passed=True,
            retry_count=0,
        )
        
        # Export
        exporter = NotebookExporter(output_dir=temp_output_dir)
        notebooks, metadata_csv, rubric_json = exporter.export_all(
            sample_dataset_schema,
            sql_output,
            python_output,
            spark_output,
        )
        
        # Verify notebook count (dataset + 2*3 sections)
        assert len(notebooks) == 7  # 1 dataset + 6 question/answer pairs
        
        # Verify metadata CSV is not empty
        assert len(metadata_csv) > 0
        assert "section" in metadata_csv
        assert "SQL" in metadata_csv
        
        # Verify rubric JSON
        assert len(rubric_json) > 0
        assert "Python" in metadata_csv

    def test_write_notebooks_creates_files(
        self,
        dspy_configured,
        sample_dataset_schema,
        temp_output_dir,
    ):
        """Test write_notebooks creates files on disk."""
        from livecoding_agent.notebook import NotebookExporter
        from livecoding_agent.models import NotebookOutput
        
        exporter = NotebookExporter(output_dir=temp_output_dir)
        
        notebooks = [
            NotebookOutput(
                filename="01_SQL.py",
                content="# Test content",
                section="SQL",
                is_answer=False,
            ),
            NotebookOutput(
                filename="01_SQL_Solution.py",
                content="# Solution content",
                section="SQL",
                is_answer=True,
            ),
        ]
        
        paths = exporter.write_notebooks(notebooks, domain="test")
        
        # Verify files were created
        assert len(paths) == 2
        assert all(p.exists() for p in paths)
        
        # Verify directory structure
        assert (temp_output_dir / "test").exists()
        assert (temp_output_dir / "test" / "Solutions").exists()

    def test_full_export_creates_metadata_csv(
        self,
        dspy_configured,
        sample_dataset_schema,
        temp_output_dir,
    ):
        """Test full export creates metadata CSV file."""
        from livecoding_agent.notebook import NotebookExporter
        from livecoding_agent.models import SectionOutput, QuestionAnswer, Difficulty
        
        qa = QuestionAnswer(
            question_number=1,
            problem_markdown="Test",
            starter_code="code",
            answer_code="answer",
            explanation="",
            solution_hints="",
            problem_metadata={},
            question_text="Test",
            difficulty=Difficulty.LEVEL1,
            points=20,
            concepts_tested=["test"],
            section="SQL",
        )
        
        section = SectionOutput(
            section_name="SQL",
            questions=[qa],
            validation_passed=True,
            retry_count=0,
        )
        
        exporter = NotebookExporter(output_dir=temp_output_dir)
        notebooks, metadata_csv, rubric_json = exporter.export_all(
            sample_dataset_schema,
            section,
            SectionOutput(section_name="Python", questions=[], validation_passed=True, retry_count=0),
            SectionOutput(section_name="Spark", questions=[], validation_passed=True, retry_count=0),
        )
        
        # Write including CSV and rubric JSON
        paths = exporter.write_notebooks(
            notebooks, domain="test", metadata_csv=metadata_csv, rubric_json=rubric_json,
        )
        
        # Check CSV file exists
        csv_path = temp_output_dir / "test" / "questions_metadata.csv"
        assert csv_path.exists()


class TestNotebookFormatValidation:
    """Test generated notebook format is valid."""

    def test_notebook_has_databricks_header(self, temp_output_dir):
        """Test notebooks start with Databricks header."""
        from livecoding_agent.notebook import NotebookExporter
        from livecoding_agent.models import DatasetSchema, TableSchema
        
        schema = DatasetSchema(
            tables=[
                TableSchema(
                    table_name="test",
                    columns=[{"name": "id", "type": "STRING", "description": "ID"}],
                    row_count=100,
                    description="Test",
                    primary_keys=["id"],
                    join_keys=[],
                ),
            ],
            domain="test",
            problem_statement="Test",
        )
        
        exporter = NotebookExporter(output_dir=temp_output_dir)
        notebook = exporter.create_dataset_notebook(schema)
        
        assert notebook.content.startswith("# Databricks notebook source")

    def test_notebook_has_command_separators(self, temp_output_dir):
        """Test notebooks have command separators between cells."""
        from livecoding_agent.notebook import NotebookExporter
        from livecoding_agent.models import DatasetSchema, TableSchema
        
        schema = DatasetSchema(
            tables=[
                TableSchema(
                    table_name="test",
                    columns=[{"name": "id", "type": "STRING", "description": "ID"}],
                    row_count=100,
                    description="Test",
                    primary_keys=["id"],
                    join_keys=[],
                ),
            ],
            domain="test",
            problem_statement="Test",
        )
        
        exporter = NotebookExporter(output_dir=temp_output_dir)
        notebook = exporter.create_dataset_notebook(schema)
        
        assert "# COMMAND ----------" in notebook.content

    def test_sql_answer_notebook_uses_magic(self, temp_output_dir):
        """Test SQL answer notebook uses %sql magic for code."""
        from livecoding_agent.notebook import NotebookExporter
        from livecoding_agent.models import SectionOutput, QuestionAnswer, Difficulty
        
        qa = QuestionAnswer(
            question_number=1,
            problem_markdown="Test",
            starter_code="-- TODO",
            answer_code="SELECT * FROM test",
            explanation="",
            solution_hints="",
            problem_metadata={},
            question_text="Test",
            difficulty=Difficulty.LEVEL1,
            points=20,
            concepts_tested=["SELECT"],
            section="SQL",
        )
        
        section = SectionOutput(
            section_name="SQL",
            questions=[qa],
            validation_passed=True,
            retry_count=0,
        )
        
        exporter = NotebookExporter(output_dir=temp_output_dir)
        notebook = exporter.create_answers_notebook(section, "01")
        
        assert "# MAGIC %sql" in notebook.content


class TestConfigurationVariations:
    """Test pipeline with different configurations."""

    @pytest.fixture
    def temp_output_dir(self):
        """Create a temporary directory for output."""
        with tempfile.TemporaryDirectory() as tmpdir:
            yield Path(tmpdir)

    def test_custom_dataset_path_used_in_notebook(self, temp_output_dir):
        """Test custom dataset path appears in notebook."""
        from livecoding_agent.notebook import NotebookExporter
        from livecoding_agent.models import DatasetSchema, TableSchema
        
        custom_path = "/custom/workspace/path"
        
        schema = DatasetSchema(
            tables=[
                TableSchema(
                    table_name="test",
                    columns=[{"name": "id", "type": "STRING", "description": "ID"}],
                    row_count=100,
                    description="Test",
                    primary_keys=["id"],
                    join_keys=[],
                ),
            ],
            domain="test",
            problem_statement="Test",
        )
        
        exporter = NotebookExporter(
            output_dir=temp_output_dir,
            dataset_path=custom_path,
        )
        notebook = exporter.create_dataset_notebook(schema)
        
        assert custom_path in notebook.content
