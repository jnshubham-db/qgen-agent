"""Unit tests for SQLQuestion signature structure.

These tests validate the signature field definitions without calling the LLM.
"""

import pytest


class TestSQLQuestionSignatureStructure:
    """Test SQLQuestion signature has correct field definitions."""

    def test_signature_class_exists(self):
        """Test SQLQuestion class can be imported."""
        from livecoding_agent.signatures import SQLQuestion
        assert SQLQuestion is not None

    def test_signature_has_required_input_fields(self):
        """Test signature defines required input fields."""
        from livecoding_agent.signatures import SQLQuestion
        
        # Get field names from the signature
        input_fields = [
            name for name, field in SQLQuestion.model_fields.items()
            if hasattr(field, 'json_schema_extra') and 
            field.json_schema_extra and 
            field.json_schema_extra.get('__dspy_field_type') == 'input'
        ]
        
        # Check required inputs exist
        assert 'question_config' in SQLQuestion.model_fields
        assert 'dataset_schema' in SQLQuestion.model_fields
        assert 'previous_questions_metadata' in SQLQuestion.model_fields

    def test_signature_has_required_output_fields(self):
        """Test signature defines required output fields."""
        from livecoding_agent.signatures import SQLQuestion
        
        # Check required outputs exist
        assert 'problem_markdown' in SQLQuestion.model_fields
        assert 'solution_sql' in SQLQuestion.model_fields
        assert 'solution_hints' in SQLQuestion.model_fields
        assert 'problem_metadata' in SQLQuestion.model_fields
        assert 'question_metadata' in SQLQuestion.model_fields

    def test_signature_docstring_contains_difficulty_semantics(self):
        """Test signature docstring contains difficulty definitions."""
        from livecoding_agent.signatures import SQLQuestion
        
        docstring = SQLQuestion.__doc__
        assert docstring is not None
        assert "Difficulty Semantics" in docstring
        assert "EASY" in docstring
        assert "MEDIUM" in docstring
        assert "HARD" in docstring

    def test_signature_docstring_contains_uniqueness_rule(self):
        """Test signature docstring contains uniqueness rules."""
        from livecoding_agent.signatures import SQLQuestion
        
        docstring = SQLQuestion.__doc__
        assert "UNIQUENESS RULE" in docstring
        assert "Do NOT generate a question similar" in docstring

    def test_solution_sql_field_description_no_magic_command(self):
        """Test solution_sql field specifies no %sql magic."""
        from livecoding_agent.signatures import SQLQuestion
        
        field = SQLQuestion.model_fields.get('solution_sql')
        assert field is not None
        # Check the field description mentions not including %sql
        desc = str(field.json_schema_extra.get('desc', '')) if field.json_schema_extra else ''
        assert '%sql' in desc.lower() or 'magic' in desc.lower()

    def test_signature_is_dspy_signature(self):
        """Test SQLQuestion is a proper DSPy signature."""
        import dspy
        from livecoding_agent.signatures import SQLQuestion
        
        assert issubclass(SQLQuestion, dspy.Signature)


class TestSQLQuestionFieldDescriptions:
    """Test field descriptions are properly defined."""

    def test_question_config_has_description(self):
        """Test question_config field has proper description."""
        from livecoding_agent.signatures import SQLQuestion
        
        field = SQLQuestion.model_fields.get('question_config')
        assert field is not None
        extra = field.json_schema_extra
        assert extra is not None
        assert 'desc' in extra
        assert 'question_number' in extra['desc']
        assert 'difficulty' in extra['desc']

    def test_dataset_schema_has_description(self):
        """Test dataset_schema field has proper description."""
        from livecoding_agent.signatures import SQLQuestion
        
        field = SQLQuestion.model_fields.get('dataset_schema')
        assert field is not None
        extra = field.json_schema_extra
        assert extra is not None
        assert 'desc' in extra
        assert 'table_name' in extra['desc']
        assert 'schema' in extra['desc']

    def test_previous_questions_metadata_has_description(self):
        """Test previous_questions_metadata field has proper description."""
        from livecoding_agent.signatures import SQLQuestion
        
        field = SQLQuestion.model_fields.get('previous_questions_metadata')
        assert field is not None
        extra = field.json_schema_extra
        assert extra is not None
        assert 'desc' in extra
        assert 'primary_concept' in extra['desc']
