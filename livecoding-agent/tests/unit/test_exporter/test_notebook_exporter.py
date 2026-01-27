"""Unit tests for NotebookExporter.

Tests the cell creation, notebook building, and export methods.
"""

import csv
import io
import pytest

from livecoding_agent.notebook import NotebookExporter
from livecoding_agent.models import (
    DatasetSchema, TableSchema, SectionOutput, QuestionAnswer, 
    Difficulty, NotebookOutput
)


class TestNotebookExporterInit:
    """Test NotebookExporter initialization."""

    def test_default_initialization(self):
        """Test default values are set correctly."""
        exporter = NotebookExporter()
        
        assert exporter.output_dir is not None
        assert exporter.dataset_path is not None

    def test_custom_dataset_path(self):
        """Test custom dataset path is used."""
        custom_path = "/custom/path"
        exporter = NotebookExporter(dataset_path=custom_path)
        
        assert exporter.dataset_path == custom_path


class TestCreateMarkdownCell:
    """Test _create_markdown_cell method."""

    @pytest.fixture
    def exporter(self):
        return NotebookExporter()

    def test_markdown_cell_starts_with_magic(self, exporter):
        """Test markdown cell starts with %md magic."""
        content = "# Header"
        result = exporter._create_markdown_cell(content)
        
        assert result.startswith("# MAGIC %md")

    def test_markdown_cell_wraps_each_line(self, exporter):
        """Test each line is wrapped with # MAGIC."""
        content = "Line 1\nLine 2\nLine 3"
        result = exporter._create_markdown_cell(content)
        
        lines = result.split("\n")
        # All lines after the header should be wrapped
        for line in lines[1:]:  # Skip first "%md" line
            assert line.startswith("# MAGIC")

    def test_markdown_cell_preserves_content(self, exporter):
        """Test content is preserved in the cell."""
        content = "## Test Header\nSome text"
        result = exporter._create_markdown_cell(content)
        
        assert "Test Header" in result
        assert "Some text" in result

    def test_markdown_cell_strips_trailing_whitespace(self, exporter):
        """Test trailing whitespace is stripped."""
        content = "Content   \n\n  "
        result = exporter._create_markdown_cell(content)
        
        # Should not have trailing empty magic lines
        assert not result.endswith("# MAGIC   ")


class TestCreateCodeCell:
    """Test _create_code_cell method."""

    @pytest.fixture
    def exporter(self):
        return NotebookExporter()

    def test_code_cell_with_title(self, exporter):
        """Test code cell includes DBTITLE."""
        code = "x = 1"
        result = exporter._create_code_cell(code, title="My Title")
        
        assert "# DBTITLE 1,My Title" in result
        assert "x = 1" in result

    def test_code_cell_without_title(self, exporter):
        """Test code cell without title."""
        code = "x = 1"
        result = exporter._create_code_cell(code)
        
        assert "DBTITLE" not in result
        assert "x = 1" in result

    def test_sql_code_cell_uses_magic(self, exporter):
        """Test SQL code cell uses %sql magic."""
        sql = "SELECT * FROM orders"
        result = exporter._create_code_cell(sql, is_sql=True)
        
        assert "# MAGIC %sql" in result
        assert "# MAGIC SELECT * FROM orders" in result

    def test_sql_code_cell_wraps_each_line(self, exporter):
        """Test SQL multiline is wrapped correctly."""
        sql = "SELECT *\nFROM orders\nWHERE id = 1"
        result = exporter._create_code_cell(sql, is_sql=True)
        
        lines = result.split("\n")
        # All SQL lines should be wrapped with MAGIC
        for line in lines:
            if line and not line.startswith("# DBTITLE"):
                assert line.startswith("# MAGIC")


class TestCreateMagicCell:
    """Test _create_magic_cell method."""

    @pytest.fixture
    def exporter(self):
        return NotebookExporter()

    def test_magic_cell_wraps_command(self, exporter):
        """Test magic command is wrapped."""
        result = exporter._create_magic_cell("%pip install faker")
        
        assert "# MAGIC %pip install faker" in result

    def test_magic_cell_with_title(self, exporter):
        """Test magic cell includes title."""
        result = exporter._create_magic_cell("%pip install faker", title="Install")
        
        assert "# DBTITLE 1,Install" in result
        assert "# MAGIC %pip install faker" in result


class TestBuildNotebookContent:
    """Test _build_notebook_content method."""

    @pytest.fixture
    def exporter(self):
        return NotebookExporter()

    def test_notebook_starts_with_header(self, exporter):
        """Test notebook starts with Databricks header."""
        cells = ["cell1", "cell2"]
        result = exporter._build_notebook_content(cells)
        
        assert result.startswith("# Databricks notebook source")

    def test_notebook_contains_command_separators(self, exporter):
        """Test cells are separated with COMMAND markers."""
        cells = ["cell1", "cell2"]
        result = exporter._build_notebook_content(cells)
        
        assert "# COMMAND ----------" in result

    def test_notebook_preserves_cells(self, exporter):
        """Test all cells are included."""
        cells = ["content1", "content2", "content3"]
        result = exporter._build_notebook_content(cells)
        
        for cell in cells:
            assert cell in result


class TestCreateDatasetNotebook:
    """Test create_dataset_notebook method."""

    @pytest.fixture
    def exporter(self):
        return NotebookExporter(dataset_path="/test/path")

    @pytest.fixture
    def sample_schema(self):
        return DatasetSchema(
            tables=[
                TableSchema(
                    table_name="orders",
                    columns=[
                        {"name": "order_id", "type": "STRING", "description": "Order ID"},
                        {"name": "amount", "type": "DECIMAL", "description": "Amount"},
                    ],
                    row_count=1000,
                    description="Orders table",
                    primary_keys=["order_id"],
                    join_keys=["user_id"],
                ),
            ],
            domain="test",
            problem_statement="Test problem",
            creation_code="print('Creating data')",
        )

    def test_dataset_notebook_has_correct_filename(self, exporter, sample_schema):
        """Test dataset notebook has correct filename."""
        result = exporter.create_dataset_notebook(sample_schema)
        
        assert result.filename == "00_Dataset_Setup.py"
        assert result.section == "Dataset"
        assert result.is_answer is False

    def test_dataset_notebook_contains_widget_setup(self, exporter, sample_schema):
        """Test dataset notebook includes widget setup."""
        result = exporter.create_dataset_notebook(sample_schema)
        
        assert "dbutils.widgets.text" in result.content
        assert "dataset_path" in result.content

    def test_dataset_notebook_contains_problem_statement(self, exporter, sample_schema):
        """Test dataset notebook includes problem statement."""
        result = exporter.create_dataset_notebook(sample_schema)
        
        assert "Test problem" in result.content

    def test_dataset_notebook_contains_table_schema(self, exporter, sample_schema):
        """Test dataset notebook includes table schema."""
        result = exporter.create_dataset_notebook(sample_schema)
        
        assert "orders Table" in result.content
        assert "order_id" in result.content

    def test_dataset_notebook_contains_creation_code(self, exporter, sample_schema):
        """Test dataset notebook includes creation code."""
        result = exporter.create_dataset_notebook(sample_schema)
        
        # Check that some form of the creation code is present (may be stripped of markdown)
        assert "Creating data" in result.content


class TestCreateQuestionsNotebook:
    """Test create_questions_notebook method."""

    @pytest.fixture
    def exporter(self):
        return NotebookExporter(dataset_path="/test/path")

    @pytest.fixture
    def sample_section(self):
        qa = QuestionAnswer(
            question_number=1,
            problem_markdown="## Problem\nFind orders",
            starter_code="-- TODO: Write query",
            answer_code="SELECT * FROM orders",
            explanation="",
            solution_hints="## Hints\n- Hint 1",
            problem_metadata={},
            question_text="Test",
            difficulty=Difficulty.LEVEL1,
            points=20,
            concepts_tested=["SELECT"],
            section="SQL",
        )
        return SectionOutput(
            section_name="SQL",
            questions=[qa],
            validation_passed=True,
            retry_count=0,
        )

    @pytest.fixture
    def sample_schema(self):
        return DatasetSchema(
            tables=[
                TableSchema(
                    table_name="orders",
                    columns=[{"name": "order_id", "type": "STRING", "description": "ID"}],
                    row_count=1000,
                    description="Orders",
                    primary_keys=["order_id"],
                    join_keys=[],
                ),
            ],
            domain="test",
            problem_statement="Test",
        )

    def test_questions_notebook_has_correct_filename(self, exporter, sample_section):
        """Test questions notebook filename."""
        result = exporter.create_questions_notebook(sample_section, "01")
        
        assert result.filename == "01_SQL.py"
        assert result.is_answer is False

    def test_questions_notebook_contains_header(self, exporter, sample_section):
        """Test questions notebook has header."""
        result = exporter.create_questions_notebook(sample_section, "01")
        
        assert "Databricks Coding Challenge - SQL" in result.content

    def test_questions_notebook_contains_question(self, exporter, sample_section):
        """Test questions notebook includes question content."""
        result = exporter.create_questions_notebook(sample_section, "01")
        
        assert "Question 1" in result.content
        assert "20 points" in result.content
        assert "Find orders" in result.content

    def test_questions_notebook_contains_starter_code(self, exporter, sample_section):
        """Test questions notebook includes starter code."""
        result = exporter.create_questions_notebook(sample_section, "01")
        
        assert "TODO: Write query" in result.content

    def test_questions_notebook_does_not_contain_answer(self, exporter, sample_section):
        """Test questions notebook does not include answer."""
        result = exporter.create_questions_notebook(sample_section, "01")
        
        assert "SELECT * FROM orders" not in result.content

    def test_questions_notebook_with_data_loading(self, exporter, sample_section, sample_schema):
        """Test questions notebook includes data loading."""
        result = exporter.create_questions_notebook(
            sample_section, "01", include_run_command=True, schema=sample_schema
        )
        
        assert "Load orders from CSV" in result.content
        assert "createOrReplaceTempView" in result.content


class TestCreateAnswersNotebook:
    """Test create_answers_notebook method."""

    @pytest.fixture
    def exporter(self):
        return NotebookExporter(dataset_path="/test/path")

    @pytest.fixture
    def sample_section(self):
        qa = QuestionAnswer(
            question_number=1,
            problem_markdown="## Problem\nFind orders",
            starter_code="-- TODO",
            answer_code="SELECT * FROM orders",
            explanation="This query selects all orders",
            solution_hints="## Hints\n- Hint 1",
            problem_metadata={},
            question_text="Test",
            difficulty=Difficulty.LEVEL1,
            points=20,
            concepts_tested=["SELECT"],
            section="SQL",
        )
        return SectionOutput(
            section_name="SQL",
            questions=[qa],
            validation_passed=True,
            retry_count=0,
        )

    def test_answers_notebook_has_correct_filename(self, exporter, sample_section):
        """Test answers notebook filename."""
        result = exporter.create_answers_notebook(sample_section, "01")
        
        assert result.filename == "01_SQL_Solution.py"
        assert result.is_answer is True

    def test_answers_notebook_contains_solution_marker(self, exporter, sample_section):
        """Test answers notebook is marked as solution."""
        result = exporter.create_answers_notebook(sample_section, "01")
        
        assert "(Solutions)" in result.content

    def test_answers_notebook_contains_hints(self, exporter, sample_section):
        """Test answers notebook includes hints."""
        result = exporter.create_answers_notebook(sample_section, "01")
        
        assert "Hints for Interviewer" in result.content
        assert "Hint 1" in result.content

    def test_answers_notebook_contains_answer_code(self, exporter, sample_section):
        """Test answers notebook includes answer code."""
        result = exporter.create_answers_notebook(sample_section, "01")
        
        assert "SELECT * FROM orders" in result.content

    def test_answers_notebook_contains_explanation(self, exporter, sample_section):
        """Test answers notebook includes explanation."""
        result = exporter.create_answers_notebook(sample_section, "01")
        
        assert "Solution Explanation" in result.content
        assert "selects all orders" in result.content


class TestCreateMetadataCSV:
    """Test create_metadata_csv method."""

    @pytest.fixture
    def exporter(self):
        return NotebookExporter()

    @pytest.fixture
    def sample_sections(self):
        sql_qa = QuestionAnswer(
            question_number=1,
            problem_markdown="SQL Problem",
            starter_code="-- TODO",
            answer_code="SELECT 1",
            explanation="",
            solution_hints="",
            problem_metadata={"grading_criteria": "Correct query"},
            question_text="SQL Test",
            difficulty=Difficulty.LEVEL1,
            points=20,
            concepts_tested=["SELECT", "WHERE"],
            section="SQL",
        )
        
        python_qa = QuestionAnswer(
            question_number=1,
            problem_markdown="Python Problem",
            starter_code="def solve(): pass",
            answer_code="def solve(): return 1",
            explanation="",
            solution_hints="",
            problem_metadata={"category": "hash_map"},
            question_text="Python Test",
            difficulty=Difficulty.LEVEL2,
            points=30,
            concepts_tested=["dictionary"],
            section="Python",
        )
        
        spark_qa = QuestionAnswer(
            question_number=1,
            problem_markdown="Spark Problem",
            starter_code="# TODO",
            answer_code="df.filter()",
            explanation="",
            solution_hints="",
            problem_metadata={"expected_optimizations": 5},
            question_text="Spark Test",
            difficulty=Difficulty.LEVEL3,
            points=100,
            concepts_tested=["broadcast"],
            section="Spark",
        )
        
        return (
            SectionOutput(section_name="SQL", questions=[sql_qa], validation_passed=True, retry_count=0),
            SectionOutput(section_name="Python", questions=[python_qa], validation_passed=True, retry_count=0),
            SectionOutput(section_name="Spark", questions=[spark_qa], validation_passed=True, retry_count=0),
        )

    def test_csv_has_required_headers(self, exporter, sample_sections):
        """Test CSV has all required headers."""
        sql, python, spark = sample_sections
        result = exporter.create_metadata_csv(sql, python, spark)
        
        reader = csv.DictReader(io.StringIO(result))
        headers = reader.fieldnames
        
        assert "section" in headers
        assert "question_number" in headers
        assert "difficulty" in headers
        assert "points" in headers
        assert "concepts_tested" in headers

    def test_csv_has_correct_row_count(self, exporter, sample_sections):
        """Test CSV has correct number of rows."""
        sql, python, spark = sample_sections
        result = exporter.create_metadata_csv(sql, python, spark)
        
        reader = csv.DictReader(io.StringIO(result))
        rows = list(reader)
        
        assert len(rows) == 3  # One from each section

    def test_csv_contains_section_data(self, exporter, sample_sections):
        """Test CSV contains data from each section."""
        sql, python, spark = sample_sections
        result = exporter.create_metadata_csv(sql, python, spark)
        
        reader = csv.DictReader(io.StringIO(result))
        rows = list(reader)
        
        sections = [row["section"] for row in rows]
        assert "SQL" in sections
        assert "Python" in sections
        assert "Spark" in sections

    def test_csv_contains_metadata_fields(self, exporter, sample_sections):
        """Test CSV contains metadata from problem_metadata."""
        sql, python, spark = sample_sections
        result = exporter.create_metadata_csv(sql, python, spark)
        
        reader = csv.DictReader(io.StringIO(result))
        rows = list(reader)
        
        # Find Python row and check category
        python_row = next(r for r in rows if r["section"] == "Python")
        assert python_row["category"] == "hash_map"
        
        # Find Spark row and check expected_optimizations
        spark_row = next(r for r in rows if r["section"] == "Spark")
        assert spark_row["expected_optimizations"] == "5"


class TestExportSection:
    """Test export_section method."""

    @pytest.fixture
    def exporter(self):
        return NotebookExporter(dataset_path="/test/path")

    @pytest.fixture
    def sample_section(self):
        qa = QuestionAnswer(
            question_number=1,
            problem_markdown="Test Problem",
            starter_code="-- TODO",
            answer_code="SELECT 1",
            explanation="",
            solution_hints="",
            problem_metadata={},
            question_text="Test",
            difficulty=Difficulty.LEVEL1,
            points=20,
            concepts_tested=["test"],
            section="SQL",
        )
        return SectionOutput(
            section_name="SQL",
            questions=[qa],
            validation_passed=True,
            retry_count=0,
        )

    def test_export_section_returns_two_notebooks(self, exporter, sample_section):
        """Test export returns both question and answer notebooks."""
        result = exporter.export_section(sample_section)
        
        assert len(result) == 2
        filenames = [nb.filename for nb in result]
        assert any("SQL.py" in f and "Solution" not in f for f in filenames)
        assert any("Solution" in f for f in filenames)

    def test_export_section_without_answer(self, exporter, sample_section):
        """Test export without answer notebook."""
        result = exporter.export_section(sample_section, include_answer=False)
        
        assert len(result) == 1
        assert "Solution" not in result[0].filename


class TestGetDefaultStarter:
    """Test _get_default_starter method."""

    @pytest.fixture
    def exporter(self):
        return NotebookExporter()

    def test_sql_starter(self, exporter):
        """Test SQL default starter."""
        result = exporter._get_default_starter("SQL")
        assert "SQL" in result or "query" in result

    def test_python_starter(self, exporter):
        """Test Python default starter."""
        result = exporter._get_default_starter("Python")
        assert "code" in result

    def test_spark_starter(self, exporter):
        """Test Spark default starter."""
        result = exporter._get_default_starter("Spark")
        assert "optimized" in result

    def test_unknown_section_starter(self, exporter):
        """Test unknown section returns generic starter."""
        result = exporter._get_default_starter("Unknown")
        assert "Code" in result or "code" in result


class TestGetSectionNote:
    """Test _get_section_note method."""

    @pytest.fixture
    def exporter(self):
        return NotebookExporter()

    def test_sql_note(self, exporter):
        """Test SQL section note."""
        result = exporter._get_section_note("SQL")
        assert "SQL" in result

    def test_python_note(self, exporter):
        """Test Python section note."""
        result = exporter._get_section_note("Python")
        assert "Python" in result

    def test_spark_note(self, exporter):
        """Test Spark section note."""
        result = exporter._get_section_note("Spark")
        assert "PySpark" in result or "performance" in result
