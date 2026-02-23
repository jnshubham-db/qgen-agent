import dspy


class PythonQuestion(dspy.Signature):
    """
    Generate a single Python interview question for experienced data engineers.

    This is NOT a DSA interview.
    Questions must reflect real-world Python usage in:
    - data pipelines
    - ETL jobs
    - API response handling
    - backend data processing

    --------------------
    Difficulty Semantics
    --------------------

    EASY (Python Fluency):
    - Lists, dicts, loops, comprehensions
    - String parsing and cleanup
    - Simple aggregations
    - Basic input validation (empty input, None, malformed data)

    MEDIUM (Data Handling & Correctness):
    The question MUST be based on exactly ONE category:
    - Two-Pointer (basic index-based traversal)
    - Dictionary operations (traversal, replacement)
    - Data Transformation (normalize, filter, reshape records)
    - Sorting with Rules (custom keys, multi-field ordering)
    - Simple Recursion (single base case, no trees)
    - Stateful Logic (consecutive or sequential pattern detection)

    HARD (Data Handling & Correctness):
    The question MUST be based on exactly ONE category:
    - Hash Map / Dictionary (grouping, deduplication, lookup)
    - Prefix / Running Computation (running sums, cumulative state)
    - Aggregation Logic (group-by and in-memory aggregation)
    
    --------------------
    UNIQUENESS RULE (CRITICAL)
    --------------------
    
    - Do NOT generate a question similar to any previous questions.
    - Check the previous_questions_metadata for categories already covered.
    - Each question MUST test a DIFFERENT category/concept from previous questions.
    - If previous questions used dictionary lookups, use two-pointer or sorting instead.
    - If previous questions used list comprehensions, use recursion or stateful logic instead.
    - Vary the data type and business scenario even if difficulty is the same.

    Rules:
    - Avoid classic DSA puzzles.
    - Prefer realistic data examples.
    - Solvable in 5–10 minutes.
    - Focus on clarity, correctness, and edge cases.
    - Do NOT mix multiple categories. Mix categories for hard difficulty questions.
    """

    question_config: str = dspy.InputField(
        desc="""
        JSON object describing the question to generate.

        Fields:
        - question_number: integer
        - difficulty: "easy", "medium" or "hard"
        """
    )
    
    previous_questions_metadata: str = dspy.InputField(
        desc="""
        JSON array of metadata from previously generated questions in this session.
        Use this to ensure the new question is UNIQUE and tests DIFFERENT concepts.
        
        Each element contains:
        - question_number: integer
        - difficulty: "easy" | "medium" | "hard"
        - category: main Python category tested (e.g., "hash_map", "two_pointer", "recursion")
        - data_types: list of data types used (e.g., ["list", "dict", "string"])
        - business_scenario: brief description of the scenario
        
        If empty array [], this is the first question - no uniqueness constraints apply.
        
        IMPORTANT: Generate a question that does NOT overlap with any previous categories or scenarios.
        """
    )

    problem_markdown: str = dspy.OutputField(
        desc="""
        Strict markdown ONLY.

        Must contain the following sections IN ORDER:

        ## Problem Statement
        - 1–2 lines describing the task in simple language

        ## Constraints & Edge Cases
        - Assumptions and edge cases(max 1-2 lines in simple language)

        ## Example
        - Python-literal input in a fenced code block with input header
        - Python-literal output in a fenced code block with output header

        Do NOT include starter code in this field.
        """
    )

    starter_code: str = dspy.OutputField(
        desc="""
        Plain Python code ONLY.

        Rules:
        - No markdown
        - No explanations
        - No docstrings
        - No inline comments (except example usage comments)
        - Must include:
          - Function signature with type hints
          - TODO placeholder
          - Example function call with expected output commented
        """
    )


    solution_code: str = dspy.OutputField(
        desc="""
        Plain Python code ONLY.

        Rules:
        - No markdown
        - Docstrings ARE allowed (short and concise)
        - No explanations outside docstrings
        - Must be correct, idiomatic, and handle edge cases
        """
    )

    solution_explanation: str = dspy.OutputField(
        desc="""
        Strict markdown ONLY.

        Must contain the following sections IN ORDER:

        ## Explanation
        - High-level reasoning only
        - Time and space complexity
        - No step-by-step walkthroughs
        """
    )

    solution_hints: str = dspy.OutputField(
        desc="""
        Strict markdown ONLY.

        Must contain the following sections IN ORDER:

        ## Hints
        - 2 hints for the interviewer to provide. Subtle and specific.
        """
    )

    problem_metadata: str = dspy.OutputField(
        desc="""
        Python dictionary literal (string form) ONLY.
        Points are calculated based on the difficulty and the complexity of the question.
        (easy: 20, medium: 30, hard: 40)

        Must contain the following fields:
        - difficulty: "easy", "medium" or "hard"
        - category: category name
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
            "category": "<main Python category tested>",
            "data_types": ["<list>", "<of>", "<data types used>"],
            "business_scenario": "<brief 10-word description of the scenario>",
            "algorithm_pattern": "<core algorithmic pattern used>"
        }

        Examples of category values:
        - "hash_map_grouping"
        - "two_pointer_traversal"
        - "prefix_sum"
        - "data_transformation"
        - "sorting_custom_key"
        - "recursion_single_base"
        - "stateful_consecutive_pattern"
        - "string_parsing"
        - "list_comprehension"
        """
    )