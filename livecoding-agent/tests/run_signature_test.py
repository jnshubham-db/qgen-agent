#!/usr/bin/env python3
"""Interactive test runner for individual signature testing.

This script allows you to test each DSPy signature individually
to verify they produce expected outputs.

Usage:
    python tests/run_signature_test.py [signature_name] [--difficulty LEVEL]

Examples:
    python tests/run_signature_test.py dataset
    python tests/run_signature_test.py sql --difficulty medium
    python tests/run_signature_test.py python --difficulty hard
    python tests/run_signature_test.py spark --difficulty easy
    python tests/run_signature_test.py all
"""

import argparse
import json
import os
import sys
import warnings
from pathlib import Path

# Suppress Pydantic serialization warnings from DSPy/LiteLLM
# These are known issues with streaming responses and don't affect output
warnings.filterwarnings("ignore", category=UserWarning, module="pydantic")
warnings.filterwarnings("ignore", message=".*PydanticSerializationUnexpectedValue.*")
warnings.filterwarnings("ignore", message=".*serialized value may not be as expected.*")

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import configure_dspy from the main codebase
# This automatically loads .env and uses DATABRICKS_LLM_ENDPOINT
from src.livecoding_agent.config import configure_dspy as _configure_dspy, settings


def configure_dspy():
    """Configure DSPy using the existing project configuration.
    
    Uses DATABRICKS_LLM_ENDPOINT from .env file.
    """
    lm = _configure_dspy()
    print(f"✓ Configured DSPy with endpoint: {settings.databricks_llm_endpoint}")
    return lm


def test_dataset_signature():
    """Test the ComplexDatasetSpec signature."""
    import dspy
    from src.livecoding_agent.signatures import ComplexDatasetSpec
    
    print("\n" + "="*60)
    print("Testing ComplexDatasetSpec Signature")
    print("="*60)
    sys.stdout.flush()
    
    generate = dspy.ChainOfThought(ComplexDatasetSpec)
    
    result = generate(
        domain="ecommerce",
        description="Online marketplace with buyers and sellers",
        base_output_path="/datasets/marketplace",
        complex_dataset=False,
        generate_third_table=False,
        large_table_rows=1000000,
        small_table_rows=10000,
    )
    
    # Flush to prevent warning interleaving with output
    sys.stdout.flush()
    sys.stderr.flush()
    
    print("\n--- Problem Statement ---")
    print(result.problem_statement)
    sys.stdout.flush()
    
    print("\n--- Dataset Schema JSON (truncated) ---")
    print(result.dataset_schema_json[:1500] + "..." if len(result.dataset_schema_json) > 1500 else result.dataset_schema_json)
    sys.stdout.flush()
    
    print("\n--- Creation Code (truncated) ---")
    print(result.creation_code[:1000] + "..." if len(result.creation_code) > 1000 else result.creation_code)
    sys.stdout.flush()
    
    # Validate JSON
    try:
        schema_json = result.dataset_schema_json.strip()
        if schema_json.startswith("```"):
            schema_json = schema_json.split("\n", 1)[1]
        if schema_json.endswith("```"):
            schema_json = schema_json.rsplit("```", 1)[0]
        parsed = json.loads(schema_json)
        print(f"\n✓ JSON parsing successful - Found {len(parsed.get('tables', []))} tables")
    except json.JSONDecodeError as e:
        print(f"\n✗ JSON parsing failed: {e}")
    
    return True


def test_sql_signature(difficulty: str = "medium"):
    """Test the SQLQuestion signature."""
    import dspy
    from src.livecoding_agent.signatures import SQLQuestion
    
    print("\n" + "="*60)
    print(f"Testing SQLQuestion Signature (difficulty: {difficulty})")
    print("="*60)
    
    generate = dspy.ChainOfThought(SQLQuestion)
    
    question_config = json.dumps({
        "question_number": 1,
        "difficulty": difficulty,
    })
    
    dataset_schema = json.dumps([
        {
            "orders": {
                "schema": {
                    "order_id": "STRING",
                    "user_id": "STRING",
                    "amount": "DECIMAL(10,2)",
                    "status": "STRING",
                    "created_at": "TIMESTAMP",
                },
                "primary_keys": ["order_id"],
                "join_keys": ["user_id"],
                "dataset_path": "/datasets/orders",
            }
        },
        {
            "users": {
                "schema": {
                    "user_id": "STRING",
                    "name": "STRING",
                    "email": "STRING",
                    "tier": "STRING",
                },
                "primary_keys": ["user_id"],
                "join_keys": ["user_id"],
                "dataset_path": "/datasets/users",
            }
        },
    ], indent=2)
    
    result = generate(
        question_config=question_config,
        dataset_schema=dataset_schema,
    )
    
    print("\n--- Problem Markdown ---")
    print(result.problem_markdown)
    
    print("\n--- Starter Code ---")
    print(result.starter_code)
    
    print("\n--- Solution SQL ---")
    print(result.solution_sql)
    
    print("\n--- Solution Explanation ---")
    print(result.solution_explanation)
    
    print("\n--- Solution Hints ---")
    print(result.solution_hints)
    
    print("\n--- Problem Metadata ---")
    print(result.problem_metadata)
    
    return True


def test_python_signature(difficulty: str = "medium"):
    """Test the PythonQuestion signature."""
    import dspy
    from src.livecoding_agent.signatures import PythonQuestion
    
    print("\n" + "="*60)
    print(f"Testing PythonQuestion Signature (difficulty: {difficulty})")
    print("="*60)
    
    generate = dspy.ChainOfThought(PythonQuestion)
    
    question_config = json.dumps({
        "question_number": 1,
        "difficulty": difficulty,
    })
    
    result = generate(
        question_config=question_config,
    )
    
    print("\n--- Problem Markdown ---")
    print(result.problem_markdown)
    
    print("\n--- Starter Code ---")
    print(result.starter_code)
    
    print("\n--- Solution Code ---")
    print(result.solution_code)
    
    print("\n--- Solution Explanation ---")
    print(result.solution_explanation)
    
    print("\n--- Solution Hints ---")
    print(result.solution_hints)
    
    print("\n--- Problem Metadata ---")
    print(result.problem_metadata)
    
    # Validate Python syntax
    import ast
    try:
        code = result.solution_code.strip()
        if code.startswith("```"):
            code = code.split("\n", 1)[1]
        if code.endswith("```"):
            code = code.rsplit("```", 1)[0]
        ast.parse(code)
        print("\n✓ Solution code is syntactically valid Python")
    except SyntaxError as e:
        print(f"\n✗ Solution code has syntax error: {e}")
    
    return True


def test_spark_signature(difficulty: str = "medium"):
    """Test the SparkQuestion signature."""
    import dspy
    from src.livecoding_agent.signatures import SparkQuestion
    
    print("\n" + "="*60)
    print(f"Testing SparkQuestion Signature (difficulty: {difficulty})")
    print("="*60)
    
    generate = dspy.ChainOfThought(SparkQuestion)
    
    question_config = json.dumps({
        "difficulty": difficulty,
    })
    
    dataset_schema = json.dumps([
        {
            "transactions": {
                "schema": {
                    "transaction_id": "STRING",
                    "user_id": "STRING",
                    "amount": "DECIMAL(10,2)",
                    "category": "STRING",
                    "created_at": "TIMESTAMP",
                },
                "primary_keys": ["transaction_id"],
                "join_keys": ["user_id"],
                "dataset_path": "/datasets/transactions",
                "context": "Large transaction table with 10M+ rows",
            }
        },
        {
            "users": {
                "schema": {
                    "user_id": "STRING",
                    "name": "STRING",
                    "tier": "STRING",
                    "region": "STRING",
                },
                "primary_keys": ["user_id"],
                "join_keys": ["user_id"],
                "dataset_path": "/datasets/users",
                "context": "Small user dimension table",
            }
        },
    ], indent=2)
    
    result = generate(
        question_config=question_config,
        dataset_schema=dataset_schema,
    )
    
    print("\n--- Problem Markdown ---")
    print(result.problem_markdown)
    
    print("\n--- Inefficient Code ---")
    print(result.inefficient_code[:1500] + "..." if len(result.inefficient_code) > 1500 else result.inefficient_code)
    
    print("\n--- Optimized Code ---")
    print(result.optimized_code[:1500] + "..." if len(result.optimized_code) > 1500 else result.optimized_code)
    
    print("\n--- Solution Explanation ---")
    print(result.solution_explanation)
    
    print("\n--- Solution Hints ---")
    print(result.solution_hints)
    
    print("\n--- Problem Metadata ---")
    print(result.problem_metadata)
    
    # Check for SparkSession anti-pattern
    if "SparkSession.builder" in result.optimized_code:
        print("\n✗ Warning: Optimized code creates SparkSession (anti-pattern)")
    else:
        print("\n✓ Optimized code does not create SparkSession")
    
    return True


def main():
    parser = argparse.ArgumentParser(
        description="Test DSPy signatures individually",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
    python tests/run_signature_test.py dataset
    python tests/run_signature_test.py sql --difficulty medium
    python tests/run_signature_test.py python --difficulty hard
    python tests/run_signature_test.py spark --difficulty easy
    python tests/run_signature_test.py all
        """
    )
    
    parser.add_argument(
        "signature",
        choices=["dataset", "sql", "python", "spark", "all"],
        help="Which signature to test",
    )
    
    parser.add_argument(
        "--difficulty",
        choices=["easy", "medium", "hard"],
        default="medium",
        help="Difficulty level for question signatures (default: medium)",
    )
    
    args = parser.parse_args()
    
    # Configure DSPy
    configure_dspy()
    
    # Run tests
    tests = {
        "dataset": lambda: test_dataset_signature(),
        "sql": lambda: test_sql_signature(args.difficulty),
        "python": lambda: test_python_signature(args.difficulty),
        "spark": lambda: test_spark_signature(args.difficulty),
    }
    
    if args.signature == "all":
        results = {}
        for name, test_fn in tests.items():
            try:
                results[name] = test_fn()
                print(f"\n✅ {name.upper()} signature test PASSED")
            except Exception as e:
                results[name] = False
                print(f"\n❌ {name.upper()} signature test FAILED: {e}")
        
        print("\n" + "="*60)
        print("SUMMARY")
        print("="*60)
        for name, passed in results.items():
            status = "✅ PASSED" if passed else "❌ FAILED"
            print(f"  {name}: {status}")
    else:
        try:
            tests[args.signature]()
            print(f"\n✅ {args.signature.upper()} signature test PASSED")
        except Exception as e:
            print(f"\n❌ {args.signature.upper()} signature test FAILED: {e}")
            import traceback
            traceback.print_exc()
            sys.exit(1)


if __name__ == "__main__":
    main()
