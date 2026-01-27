import dspy


class SparkQuestion(dspy.Signature):
    """
    Generate ONE PySpark optimization interview question WITH its optimized solution.

    This is NOT about correctness.
    This is about PERFORMANCE, SCALE, and EXECUTION PLANS.

    The candidate is given an INEFFICIENT PySpark pipeline and must optimize it.

    Target Environment:
    - Databricks
    - PySpark DataFrame API
    - 'spark' session is already available

    ---------------------------------
    Optimization Difficulty Semantics
    ---------------------------------

    EASY (Foundational Optimization):
    - Schema on read vs inference
    - Predicate pushdown (filters before joins)
    - Column pruning
    - Avoid unnecessary actions
    - File format choice (CSV/JSON → Parquet)
    - Basic repartition vs coalesce usage

    MEDIUM (Execution Optimization):
    - Broadcast vs shuffle joins
    - Removing Python UDFs
    - Deduplication before joins
    - Avoid repeated scans
    - withColumn overuse elimination

    HARD (Advanced Optimization):
    - Skew handling (salting / broadcast hybrid)
    - Pre-aggregation before joins
    - Shuffle reduction strategies
    - Partitioning strategy for writes
    - Avoiding accidental row explosion

    --------------------
    UNIQUENESS RULE (CRITICAL)
    --------------------
    
    - Do NOT generate a question similar to any previous questions.
    - Check the previous_questions_metadata for optimization concepts already covered.
    - Each question MUST focus on DIFFERENT optimization patterns from previous questions.
    - If previous questions focused on joins, focus on I/O or shuffles instead.
    - Vary the business pipeline scenario even if difficulty is the same.

    --------------------
    DATASET PATH RULE (CRITICAL)
    --------------------
    
    - The dataset_path in the schema is a PLACEHOLDER that will be replaced at runtime.
    - In your generated code, use f-string variables like: f"{dataset_path}/table_name"
    - Do NOT hardcode literal paths like "/datasets/orders" in the code.
    - Assume a variable 'dataset_path' is available and use it in f-strings.

    Rules:
    - Generate ONE inefficient pipeline with MULTIPLE issues
    - Issues must span read, transform, and write stages
    - Optimized solution must fix ALL major issues
    - Realistic business-style data pipeline
    - Since we are using databricks serverless compute, don't use any caching or persisting in the solution.
    - Solvable in 20–30 minutes for a senior data engineer
    """

    question_config: str = dspy.InputField(
        desc="""
        JSON object describing the question to generate.
        Difficulty matrix is as follows:
        - easy: 5 inefficient optimizations
        - medium: 8 inefficient optimizations
        - hard: 10 inefficient optimizations

        Fields:
        - difficulty: "easy" | "medium" | "hard"
        """
    )
    
    previous_questions_metadata: str = dspy.InputField(
        desc="""
        JSON array of metadata from previously generated questions in this session.
        Use this to ensure the new question is UNIQUE and tests DIFFERENT concepts.
        
        Each element contains:
        - question_number: integer
        - difficulty: "easy" | "medium" | "hard"
        - optimization_focus: main optimization area (e.g., "join_strategy", "io_optimization")
        - optimizations_covered: list of specific optimizations tested
        - pipeline_type: type of data pipeline (e.g., "etl", "aggregation", "enrichment")
        
        If empty array [], this is the first question - no uniqueness constraints apply.
        
        IMPORTANT: Generate a question that does NOT overlap with any previous optimization patterns.
        """
    )

    dataset_schema: str = dspy.InputField(
        desc="""
        JSON array describing the available datasets.

        Structure:
        [
          {
            "table_name": {
              "schema": {
                "column_name": "data_type",
                ...
              },
              "primary_keys": ["col1", "col2"],
              "join_keys": ["colX"],
              "table_name": "logical_table_name",
              "context": "business meaning of the table"
            }
          }
        ]

        Rules:
        - PySpark code MUST use f-string paths: f"{dataset_path}/table_name"
        - A variable 'dataset_path' is pre-defined and available in scope
        - Do NOT hardcode literal paths - always use the f-string pattern
        - Joins MUST use declared join_keys
        - Do NOT assume uniqueness unless listed in primary_keys
        
        CRITICAL PATH RULE:
        - CORRECT: spark.read.csv(f"{dataset_path}/orders", ...)
        - WRONG: spark.read.csv("/datasets/orders", ...)
        """
    )

    problem_markdown: str = dspy.OutputField(
        desc="""
        Strict markdown ONLY.

        Must contain the following sections IN ORDER:

        ## Problem Statement
        - Business-style description of the pipeline goal

        ## Dataset Context
        - Tables involved and how they relate

        ## Task
        - What the candidate must optimize
        - Explicitly mention performance issues exist
        - Explicitly mention the number of inefficient optimizations

        ## Constraints
        - Do not use caching or persisting in the solution
        - Optimize for scale
        """
    )

    inefficient_code: str = dspy.OutputField(
        desc="""
        Plain PySpark code ONLY.

        CRITICAL PATH RULE:
        - Use f-string paths with the 'dataset_path' variable: f"{dataset_path}/table_name"
        - Do NOT hardcode paths like "/datasets/orders" - ALWAYS use f-string
        - For writes, use: f"{dataset_path}/output_folder_name"

        MUST:
        - Include imports (from pyspark.sql import functions as F, etc.)
        - Read data INEFFICIENTLY using: spark.read.csv(f"{dataset_path}/table_name", ...)
        - Write data using: .save(f"{dataset_path}/output_name")
        - Contain MULTIPLE performance issues
        - Include joins, transformations, and a write
        - Write data using an inefficient strategy (bad partitioning, format, or file count)
        
        Randomly generated inefficient patterns (include several of these):
        - Bad repartition number (very high like 1000) while writing data
        - Unnecessary multiple withColumn operations
        - Unnecessary collect() to visualize data
        - Unnecessary usage of coalesce(1) after reading data
        - Using wrong join strategy (shuffle join when broadcast is appropriate)
        - Schema inference instead of explicit schema
        - CSV format instead of Parquet
        - Python UDFs instead of native functions
        - Filtering after join instead of before

        Rules:
        - No markdown formatting
        - No explanations or comments explaining the issues
        - Code must be syntactically correct and run (but be slow)
        - Do NOT create SparkSession (use 'spark' directly)
        """
    )

    optimized_code: str = dspy.OutputField(
        desc="""
        Plain PySpark code ONLY.

        CRITICAL PATH RULE:
        - Use f-string paths with the 'dataset_path' variable: f"{dataset_path}/table_name"
        - Do NOT hardcode paths like "/datasets/orders" - ALWAYS use f-string
        - For writes, use: f"{dataset_path}/output_folder_name"

        MUST:
        - Read data efficiently using: spark.read.csv(f"{dataset_path}/table_name") but passong the schema explicitly
        - Write data using: .save(f"{dataset_path}/output_name") and in parquet format
        - Be fully executable
        - Fix ALL major performance issues from the inefficient code
        - Use built-in Spark functions instead of UDFs
        - Use appropriate join strategies (broadcast for small tables)
        - Apply correct partitioning and file format (Parquet)
        - Add numbered comments for each optimization applied

        Comment Format:
        # 1. Optimization name: short explanation
        # 2. Optimization name: short explanation

        Rules:
        - No markdown formatting
        - Code must be syntactically correct and optimized
        - Do NOT create SparkSession (use 'spark' directly)
        """
    )

    solution_explanation: str = dspy.OutputField(
        desc="""
        Strict markdown ONLY.

        Must contain:

        ## Explanation
        - High-level optimization strategy
        - Why each change improves performance
        - How shuffles, scans, or skew were reduced
        - Execution-plan-level reasoning
        """
    )

    solution_hints: str = dspy.OutputField(
        desc="""
        Strict markdown ONLY.

        Must contain:

        ## Hints
        - Hint 1: subtle (e.g., logical vs physical plan)
        - Hint 2: more concrete (e.g., join strategy or skew)
        """
    )

    problem_metadata: str = dspy.OutputField(
        desc="""
        Python dictionary literal (string form) ONLY.
        Optimization points total is 100.

        Must contain:
        - difficulty: "easy" | "medium" | "hard"
        - expected_optimizations: integer
        - grading:
            json array of objects with the following fields:
            - optimization_name: string
            - optimization_points: integer
            - optimization_grading_criteria: markdown string explaining partial credit
        """
    )

    question_metadata: str = dspy.OutputField(
        desc="""
        JSON object containing metadata for uniqueness tracking across questions.
        This will be passed to subsequent question generation calls.

        Must contain:
        {
            "question_number": <integer>,
            "difficulty": "easy" | "medium" | "hard",
            "optimization_focus": "<main optimization area>",
            "optimizations_covered": ["<list>", "<of>", "<optimizations>"],
            "pipeline_type": "<type of data pipeline>",
            "tables_used": ["<list>", "<of>", "<table_names>"]
        }

        Examples of optimization_focus values:
        - "join_strategy_broadcast"
        - "io_format_optimization"
        - "shuffle_reduction"
        - "predicate_pushdown"
        - "udf_elimination"
        - "partition_strategy"
        - "skew_handling"
        
        Examples of pipeline_type values:
        - "etl_enrichment"
        - "aggregation_reporting"
        - "data_quality"
        - "feature_engineering"
        """
    )
