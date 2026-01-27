"""Unit tests for SparkQuestion signature structure.

These tests validate the signature field definitions without calling the LLM.
"""

import pytest


class TestSparkQuestionSignatureStructure:
    """Test SparkQuestion signature has correct field definitions."""

    def test_signature_class_exists(self):
        """Test SparkQuestion class can be imported."""
        from livecoding_agent.signatures import SparkQuestion
        assert SparkQuestion is not None

    def test_signature_has_required_input_fields(self):
        """Test signature defines required input fields."""
        from livecoding_agent.signatures import SparkQuestion
        
        assert 'question_config' in SparkQuestion.model_fields
        assert 'dataset_schema' in SparkQuestion.model_fields
        assert 'previous_questions_metadata' in SparkQuestion.model_fields

    def test_signature_has_required_output_fields(self):
        """Test signature defines required output fields."""
        from livecoding_agent.signatures import SparkQuestion
        
        assert 'problem_markdown' in SparkQuestion.model_fields
        assert 'inefficient_code' in SparkQuestion.model_fields
        assert 'optimized_code' in SparkQuestion.model_fields
        assert 'solution_hints' in SparkQuestion.model_fields
        assert 'problem_metadata' in SparkQuestion.model_fields
        assert 'question_metadata' in SparkQuestion.model_fields

    def test_signature_docstring_contains_optimization_semantics(self):
        """Test signature docstring contains optimization difficulty levels."""
        from livecoding_agent.signatures import SparkQuestion
        
        docstring = SparkQuestion.__doc__
        assert docstring is not None
        assert "Optimization" in docstring
        assert "EASY" in docstring
        assert "MEDIUM" in docstring
        assert "HARD" in docstring

    def test_signature_docstring_contains_uniqueness_rule(self):
        """Test signature docstring contains uniqueness rules."""
        from livecoding_agent.signatures import SparkQuestion
        
        docstring = SparkQuestion.__doc__
        assert "UNIQUENESS RULE" in docstring

    def test_signature_docstring_contains_dataset_path_rule(self):
        """Test signature docstring contains dataset path rules."""
        from livecoding_agent.signatures import SparkQuestion
        
        docstring = SparkQuestion.__doc__
        assert "DATASET PATH RULE" in docstring
        assert "f\"{dataset_path}" in docstring or 'dataset_path' in docstring

    def test_signature_is_dspy_signature(self):
        """Test SparkQuestion is a proper DSPy signature."""
        import dspy
        from livecoding_agent.signatures import SparkQuestion
        
        assert issubclass(SparkQuestion, dspy.Signature)

    def test_signature_docstring_no_spark_session(self):
        """Test signature mentions not creating SparkSession."""
        from livecoding_agent.signatures import SparkQuestion
        
        docstring = SparkQuestion.__doc__
        # Check that it mentions spark session is available
        assert 'spark' in docstring.lower()


class TestSparkQuestionFieldDescriptions:
    """Test field descriptions are properly defined."""

    def test_question_config_has_difficulty_matrix(self):
        """Test question_config field mentions difficulty matrix."""
        from livecoding_agent.signatures import SparkQuestion
        
        field = SparkQuestion.model_fields.get('question_config')
        assert field is not None
        extra = field.json_schema_extra
        assert extra is not None
        desc = extra.get('desc', '')
        assert 'difficulty' in desc.lower()

    def test_dataset_schema_mentions_fstring_paths(self):
        """Test dataset_schema field mentions f-string paths."""
        from livecoding_agent.signatures import SparkQuestion
        
        field = SparkQuestion.model_fields.get('dataset_schema')
        assert field is not None
        extra = field.json_schema_extra
        assert extra is not None
        desc = extra.get('desc', '')
        assert 'dataset_path' in desc

    def test_inefficient_code_has_path_rule(self):
        """Test inefficient_code field mentions path rule."""
        from livecoding_agent.signatures import SparkQuestion
        
        field = SparkQuestion.model_fields.get('inefficient_code')
        assert field is not None
        extra = field.json_schema_extra
        assert extra is not None
        desc = extra.get('desc', '')
        assert 'dataset_path' in desc or 'f-string' in desc.lower()

    def test_optimized_code_has_path_rule(self):
        """Test optimized_code field mentions path rule."""
        from livecoding_agent.signatures import SparkQuestion
        
        field = SparkQuestion.model_fields.get('optimized_code')
        assert field is not None
        extra = field.json_schema_extra
        assert extra is not None
        desc = extra.get('desc', '')
        assert 'dataset_path' in desc or 'f-string' in desc.lower()

    def test_question_metadata_has_optimization_focus_examples(self):
        """Test question_metadata field mentions optimization focus."""
        from livecoding_agent.signatures import SparkQuestion
        
        field = SparkQuestion.model_fields.get('question_metadata')
        assert field is not None
        extra = field.json_schema_extra
        assert extra is not None
        desc = extra.get('desc', '')
        assert 'optimization_focus' in desc
