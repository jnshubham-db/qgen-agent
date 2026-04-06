import dspy


class SQLQuestion(dspy.Signature):
    """
    Generate ONE complete SQL interview question AND its reference solution.

    SQL is NOT standalone.
    Every question and solution MUST be derived strictly from the provided dataset schema.

    Target Engine:
    - Spark SQL (Databricks compatible)

    --------------------
    Difficulty Semantics
    --------------------

    EASY (Core SQL)(Use any one of the following concepts):
    - GROUP BY with HAVING
    - INNER / LEFT joins with NULL handling
    - Basic window functions (ROW_NUMBER, RANK, DENSE_RANK)
    - Awareness of duplicate rows

    MEDIUM (Advanced SQL)(Use any one of the following concepts):
    - Deduplication using window functions
    - GROUP BY combined with window functions
    - Complex window functions (LAG, LEAD, RANK, DENSE_RANK)
    - Group by combined with joins and having clause.
    - Window functions combined with joins.
    - Many-to-many joins and row amplification control
    - forward fill and backward fill logic
    - Explode / lateral view logic

    HARD (Expert SQL)(Use any one of the following concepts):
    - LAG / LEAD for sequential or consecutive patterns
    - Tie-aware ranking logic
    - Multi-stage aggregation pipelines (CTEs)
    - Correctness under scale (no accidental row explosion)

    --------------------
    UNIQUENESS RULE (CRITICAL)
    --------------------
    
    - Do NOT generate a question similar to any previous questions.
    - Check the previous_questions_metadata for concepts already covered.
    - Each question MUST test a DIFFERENT primary concept from previous questions.
    - If previous questions used GROUP BY, use window functions instead.
    - If previous questions used basic joins, use CTEs or subqueries instead.
    - Vary the business scenario even if difficulty is the same.

    Rules:
    - One primary concept cluster per question
    - Realistic business context
    - Solvable in 5–15 minutes
    """


    question_config: str = dspy.InputField(
        desc="""
        JSON object describing the question to generate.

        Fields:
        - question_number: integer
        - difficulty: "easy", "medium", or "hard"
        """
    )
    
    previous_questions_metadata: str = dspy.InputField(
        desc="""
        JSON array of metadata from previously generated questions in this session.
        Use this to ensure the new question is UNIQUE and tests DIFFERENT concepts.
        
        Each element contains:
        - question_number: integer
        - difficulty: "easy" | "medium" | "hard"
        - primary_concept: main SQL concept tested (e.g., "window_functions", "cte", "joins")
        - secondary_concepts: list of other concepts used
        - business_scenario: brief description of the scenario
        
        If empty array [], this is the first question - no uniqueness constraints apply.
        
        IMPORTANT: Generate a question that does NOT overlap with any previous concepts or scenarios.
        """
    )

    dataset_schema: str = dspy.InputField(
        desc="""
        JSON array describing the available datasets and their relationships.

        Each element in the array represents ONE table and MUST have the following structure:

        [
        {
            "table_name": {
            "schema": {
                "column_name": "data_type",
                "column_name": "data_type",
                ...
            },
            "primary_keys": ["primary_key_column1", "primary_key_column2", ...],
            "join_keys": ["join_key_column1", "join_key_column2", ...],
            "dataset_path": "path_or_table_identifier"
            }
        },
        ...
        ]

        Field semantics:
        - table_name:
            Logical name to be used in SQL queries.
        - schema:
            Column-to-data-type mapping for the table.
        - primary_keys:
            Columns that uniquely identify a row in this table.
        - join_keys:
            Columns commonly used to join this table with other tables.
            These keys may overlap with primary keys or be foreign keys.
        - dataset_path:
            Physical location or catalog identifier for the dataset
            (e.g., Databricks table name or file path).

        Rules:
        - SQL MUST reference tables using table_name.
        - SQL joins MUST be based on declared join_keys.
        - Do NOT assume uniqueness unless a column is listed in primary_keys.
        """
    )


    problem_markdown: str = dspy.OutputField(
        desc="""
        Strict markdown ONLY.

        Must contain the following sections IN ORDER:

        ## Problem Statement
        - Clear business-style requirement

        ## Dataset Context
        - Tables involved and how they relate (textual, no SQL)

        ## Requirements
        - Bullet points of what the query must achieve

        ## Expected Output
        - Markdown table with column names and 5–10 sample rows
        """
    )

    solution_sql: str = dspy.OutputField(
        desc="""
        Plain Spark SQL ONLY.

        Rules:
        - Do NOT include %sql magic command (it will be added automatically)
        - No markdown formatting or code blocks
        - No explanations or comments (except inline SQL comments if needed)
        - Must be executable SQL as-is
        - Prefer CTEs for clarity
        - Start directly with WITH or SELECT statement
        """
    )

    solution_explanation: str = dspy.OutputField(
        desc="""
        Strict markdown ONLY.

        Must contain:

        ## Explanation
        - High-level approach
        - Why this is correct
        - How it avoids common pitfalls (duplicates, row explosion)
        - Performance considerations
        """
    )

    solution_hints: str = dspy.OutputField(
        desc="""
        Strict markdown ONLY.

        Must contain:

        ## Hints
        - Hint 1: conceptual nudge
        - Hint 2: more concrete but still partial
        """
    )

    problem_metadata: str = dspy.OutputField(
        desc="""
        Python dictionary literal (string form) ONLY.
        Points are calculated based on the difficulty and the complexity of the question.
        (easy: 20, medium: 30, hard: 40)

        Must contain:
        - difficulty: "easy" | "medium" | "hard"
        - concepts_to_test: list
        - question_number: integer
        - points: integer
        - grading_criteria: a dictionary with two keys:
            - "Summary": a concise one-line string summarising the main grading criterion
            - "Partial_marking": a list of dicts, each with "points" (integer, negative for deductions) and "summary" (string). Leave as empty list [] if no partial credit rules apply. Only apply 1 partial marking rule if points is greater than 30.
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
            "primary_concept": "<main SQL concept tested>",
            "secondary_concepts": ["<list>", "<of>", "<other concepts>"],
            "business_scenario": "<brief 10-word description of the scenario>",
            "tables_used": ["<list>", "<of>", "<table_names>"],
            "output_granularity": "<row-level | aggregated | single-value>"
        }

        Examples of primary_concept values:
        - "window_functions_lag_lead"
        - "cte_multi_stage"
        - "group_by_having"
        - "self_join"
        - "deduplication"
        - "consecutive_pattern_detection"
        - "ranking_with_ties"
        """
    )
