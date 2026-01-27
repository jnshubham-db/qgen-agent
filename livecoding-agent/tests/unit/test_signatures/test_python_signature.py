"""Unit tests for PythonQuestion signature structure.

These tests validate the signature field definitions without calling the LLM.
"""

import pytest


class TestPythonQuestionSignatureStructure:
    """Test PythonQuestion signature has correct field definitions."""

    def test_signature_class_exists(self):
        """Test PythonQuestion class can be imported."""
        from livecoding_agent.signatures import PythonQuestion
        assert PythonQuestion is not None

    def test_signature_has_required_input_fields(self):
        """Test signature defines required input fields."""
        from livecoding_agent.signatures import PythonQuestion
        
        assert 'question_config' in PythonQuestion.model_fields
        assert 'previous_questions_metadata' in PythonQuestion.model_fields

    def test_signature_has_required_output_fields(self):
        """Test signature defines required output fields."""
        from livecoding_agent.signatures import PythonQuestion
        
        assert 'problem_markdown' in PythonQuestion.model_fields
        assert 'starter_code' in PythonQuestion.model_fields
        assert 'solution_code' in PythonQuestion.model_fields
        assert 'solution_hints' in PythonQuestion.model_fields
        assert 'problem_metadata' in PythonQuestion.model_fields
        assert 'question_metadata' in PythonQuestion.model_fields

    def test_signature_docstring_contains_difficulty_semantics(self):
        """Test signature docstring contains difficulty definitions."""
        from livecoding_agent.signatures import PythonQuestion
        
        docstring = PythonQuestion.__doc__
        assert docstring is not None
        assert "Difficulty Semantics" in docstring
        assert "EASY" in docstring
        assert "MEDIUM" in docstring

    def test_signature_docstring_contains_uniqueness_rule(self):
        """Test signature docstring contains uniqueness rules."""
        from livecoding_agent.signatures import PythonQuestion
        
        docstring = PythonQuestion.__doc__
        assert "UNIQUENESS RULE" in docstring

    def test_signature_docstring_mentions_categories(self):
        """Test signature docstring mentions Python categories."""
        from livecoding_agent.signatures import PythonQuestion
        
        docstring = PythonQuestion.__doc__
        assert "Hash Map" in docstring or "Dictionary" in docstring
        assert "Two-Pointer" in docstring or "Sorting" in docstring

    def test_signature_is_dspy_signature(self):
        """Test PythonQuestion is a proper DSPy signature."""
        import dspy
        from livecoding_agent.signatures import PythonQuestion
        
        assert issubclass(PythonQuestion, dspy.Signature)

    def test_starter_code_field_mentions_function_signature(self):
        """Test starter_code field requires function signature."""
        from livecoding_agent.signatures import PythonQuestion
        
        field = PythonQuestion.model_fields.get('starter_code')
        assert field is not None
        extra = field.json_schema_extra
        assert extra is not None
        desc = extra.get('desc', '')
        assert 'function' in desc.lower() or 'def' in desc.lower()


class TestPythonQuestionFieldDescriptions:
    """Test field descriptions are properly defined."""

    def test_question_config_has_description(self):
        """Test question_config field has proper description."""
        from livecoding_agent.signatures import PythonQuestion
        
        field = PythonQuestion.model_fields.get('question_config')
        assert field is not None
        extra = field.json_schema_extra
        assert extra is not None
        assert 'desc' in extra
        assert 'difficulty' in extra['desc']

    def test_question_metadata_has_category_examples(self):
        """Test question_metadata field mentions category examples."""
        from livecoding_agent.signatures import PythonQuestion
        
        field = PythonQuestion.model_fields.get('question_metadata')
        assert field is not None
        extra = field.json_schema_extra
        assert extra is not None
        desc = extra.get('desc', '')
        assert 'category' in desc.lower()
