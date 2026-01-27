"""DSPy Signatures for code fixing and refactoring."""

import dspy


class SQLCodeFix(dspy.Signature):
    """Fix SQL code based on validation errors.

    You are an expert SQL developer and databricks notebook developer. You have code that failed validation.
    Your task is to fix the code to address the specific errors while:
    1. Maintaining the original intent and logic
    2. Fixing all syntax and logical errors
    3. Ensuring the query answers the original question correctly
    4. Using the correct table and column names from the schema

    Strict:
    Output MUST be a valid databricks notebook source code.
    Do not optimize or write any new code just fix syntax and logical errors.
    """

    original_code: str = dspy.InputField(desc="The original SQL code that failed validation. Entire databricks notebook source code.")
    error_message: str = dspy.InputField(desc="The validation error message with stack trace describing what went wrong")
    question_text: str = dspy.InputField(desc="The original question/problem statement the code was trying to solve")
    dataset_schema: str = dspy.InputField(desc="The dataset schema with table and column definitions")
    suggestions: str = dspy.InputField(desc="Optional suggestions for fixing the code", default="")

    fixed_code: str = dspy.OutputField(desc="The corrected SQL code that addresses all errors. Entire databricks notebook source code.")


class PythonCodeFix(dspy.Signature):
    """Fix Python code based on validation errors.

    You are an expert Python developer. You have code that failed validation.
    Your task is to fix the code to address the specific errors while:
    1. Maintaining the original intent and algorithm
    2. Fixing all syntax errors (indentation, missing colons, etc.)
    3. Fixing all logical errors (wrong conditions, off-by-one, etc.)
    4. Ensuring the solution is correct and handles edge cases

    Strict:
    Output MUST be a valid databricks notebook source code.
    Do not optimize or write any new code just fix syntax and logical errors.
    """

    original_code: str = dspy.InputField(desc="The original Python code that failed validation. Entire databricks notebook source code.")
    error_message: str = dspy.InputField(desc="The validation error message with stack trace describing what went wrong")
    question_text: str = dspy.InputField(desc="The original question/problem statement the code was trying to solve")
    suggestions: str = dspy.InputField(desc="Optional suggestions for fixing the code", default="")

    fixed_code: str = dspy.OutputField(desc="The corrected Python code that addresses all errors. Entire databricks notebook source code.")


class SparkCodeFix(dspy.Signature):
    """Fix PySpark code based on validation errors.

    You are an expert PySpark developer. You have code that failed validation.
    Your task is to fix the code to address the specific errors while:
    
    1. Fixing all syntax errors
    2. Fixing all logical errors
    3. Fix all import issues by importing the necessary libraries

    IMPORTANT: DO NOT create SparkSession - 'spark' is already available.
    Strict:
    Output MUST be a valid databricks notebook source code.
    Do not optimize or change the code at all just fix syntax and logical errors.
    
    """

    original_code: str = dspy.InputField(desc="The original PySpark code that failed validation. Entire databricks notebook source code.")
    error_message: str = dspy.InputField(desc="The validation error message with stack trace describing what went wrong")
    question_text: str = dspy.InputField(desc="The original question/problem statement the code was trying to solve. This is just for the context don't optimize the code at all.")
    dataset_schema: str = dspy.InputField(desc="The dataset schema with table and column definitions")
    suggestions: str = dspy.InputField(desc="Optional suggestions for fixing the code", default="")

    fixed_code: str = dspy.OutputField(desc="The corrected PySpark code that addresses all errors. Entire databricks notebook source code.")
