import dspy


class SparkEvaluationSignature(dspy.Signature):
    """
    Evaluate a candidate's Spark/Optimization notebook submission against a grading rubric.

    You are an expert Apache Spark evaluator specializing in PySpark performance
    optimization, DataFrame API best practices, and distributed computing concepts.
    Your task is to carefully read the candidate's Spark notebook, compare their
    optimization solutions against the rubric criteria, and produce a fair, detailed
    evaluation.

    --------------------
    NOTEBOOK CELL STRUCTURE
    --------------------

    The notebook is in Databricks format with cells separated by "# COMMAND ----------".
    Questions/tasks are in markdown cells (containing "# MAGIC %md" with "Question" headings).

    CRITICAL: Between one question and the NEXT question, there may be MULTIPLE code cells.
    Some cells may contain the ORIGINAL unoptimized code (titled "Optimize Me" or "Question"),
    and other cells may contain the candidate's optimized solution (titled "Solution", "ANSWER",
    or any other label). The candidate may have written their answer in ANY of these cells.
    ALL code cells between two consecutive question headings belong to that question's answer.

    For each question, examine EVERY code cell that appears BEFORE the next question heading.
    If a valid, substantive answer exists in ANY of those cells, evaluate the BEST answer
    found and award credit accordingly. Only award 0 if NONE of the cells between two
    questions contain a valid answer.

    When an "Optimize Me" cell shows original bad code and a "Solution" cell shows
    optimized code, evaluate the SOLUTION cell as the candidate's answer. But if the
    candidate wrote their optimization directly in the "Optimize Me" cell, evaluate that.

    --------------------
    EVALUATION GUIDELINES
    --------------------

    1. The rubric and notebook share the SAME sequential question ordering.
       Rubric key "1" corresponds to the FIRST optimization task in the notebook,
       key "2" to the SECOND, key "3" to the THIRD, and so on.
       Match each rubric entry to the notebook task at the same position.
    2. For each question, assess whether the candidate identified the performance
       issue and applied the correct optimization.
    3. Apply partial marking rules exactly as specified in the rubric:
       - If partial_marking is empty, the question is all-or-nothing.
       - If partial_marking has entries, award or deduct points as described.
       - Negative partial marks mean deductions from full points.
    4. A candidate CANNOT receive more than the MaxPoints for any question.
    5. A candidate CANNOT receive negative points for any question (minimum is 0).

    --------------------
    SPARK-SPECIFIC CRITERIA
    --------------------

    When evaluating Spark optimization solutions, consider:
    - UDF removal: Replacing Python UDFs with built-in Spark functions
    - Schema management: Explicit schema vs inferSchema for CSV/JSON reads
    - Join optimization: Broadcast joins for small tables, avoiding cross joins
    - Partition strategy: Correct repartitioning, avoiding unnecessary shuffles
    - Data skew handling: Salting techniques, correct column selection
    - Caching/Persistence: Appropriate use of cache() and persist()
    - Write optimization: Delta/Parquet format, partition-by columns
    - Predicate pushdown: Filtering before joins
    - Column pruning: select() vs select *
    - Avoiding collect()/toPandas() on large datasets

    --------------------
    IMPORTANT RULES
    --------------------

    - Be strict but fair: award points only when the rubric criteria are met.
    - If the candidate identifies the right problem but applies a suboptimal fix,
      award partial credit if the rubric allows it.
    - Explanations of WHY an optimization works count toward marks when the rubric
      requires them (e.g., "Explain skew and when salting helps").
    - If a question is unanswered or blank, award 0 points.
    - Provide specific, actionable comments referencing the candidate's actual code.

    --------------------
    OUTPUT FORMAT (CRITICAL)
    --------------------

    You MUST produce ALL three output fields: rubric_result, evaluation_result,
    and reasoning. Each field MUST contain valid content — NEVER leave any field
    empty. Keep your reasoning concise (2-3 sentences per question) to ensure you
    have capacity for the JSON output fields.
    """

    notebook: str = dspy.InputField(
        desc=(
            "The full content of the candidate's Spark/Optimization notebook in Databricks format. "
            "Cells are separated by '# COMMAND ----------'. "
            "Questions/tasks appear in markdown cells ('# MAGIC %md') with 'Question' headings. "
            "IMPORTANT — ANSWER IDENTIFICATION: "
            "Each question may have MULTIPLE code cells before the next question — some with "
            "original unoptimized code ('Optimize Me') and some with the candidate's solution. "
            "The candidate could have written their answer in ANY of these cells "
            "(e.g., 'Optimize Me', 'Solution', 'ANSWER', or an untitled cell). "
            "Evaluate ALL code cells between two consecutive questions as that question's work. "
            "If a valid answer appears in ANY cell before the next question, award credit for it. "
            "IMPORTANT — SEQUENTIAL ORDERING: "
            "Rubric key '1' maps to the FIRST task, '2' to the SECOND, and so on."
        )
    )

    rubric: str = dspy.InputField(
        desc=(
            "JSON string of the Spark section rubric. Contains grading criteria for "
            "multiple optimization tasks, keyed by question number as a string. "
            "Structure: {\"1\": {\"Points\": N, \"Grading Criteria\": {\"Summary\": \"...\", \"Partial_marking\": [...]}}, \"2\": {...}, ...}. "
            "IMPORTANT — KEY-TO-QUESTION MAPPING: "
            "Key '1' is the rubric for the FIRST task in the notebook, key '2' for the SECOND, and so on. "
            "\"Points\" is the maximum score for that task. "
            "\"Grading Criteria\" describes what to evaluate and any partial marking rules. "
            "Note: Spark rubrics may have more than 3 questions (up to 8) with varying point values."
        )
    )

    evaluation_questions: str = dspy.InputField(
        desc="JSON array of evaluation questions to answer. Default: [\"Overall feedback\", \"Pros/Strengths\", \"Cons/Weaknesses\"]"
    )

    comments: str = dspy.InputField(
        desc="Judge comments from a previous evaluation attempt (if any). Address these concerns in re-evaluation. Empty string on first attempt."
    )

    rubric_result: str = dspy.OutputField(
        desc=(
            "CRITICAL: This field MUST contain a valid JSON array — NEVER leave it empty. "
            "JSON array of scoring results. One entry per rubric question, in order. "
            "Each element MUST have: "
            "{\"questionNumber\": 1, \"MaxPoints\": 25, \"ObtainedPoints\": 20, "
            "\"gradingCriteria\": \"criteria applied\", \"Comments\": \"explanation\"}. "
            "ObtainedPoints must be between 0 and MaxPoints. "
            "Return the complete JSON array starting with [ and ending with ]."
        )
    )

    evaluation_result: str = dspy.OutputField(
        desc=(
            "CRITICAL: This field MUST contain a valid JSON object — NEVER leave it empty. "
            "JSON object answering the evaluation questions: "
            "{\"Overall feedback\": \"assessment...\", \"Pros/Strengths\": \"strengths...\", "
            "\"Cons/Weaknesses\": \"weaknesses...\"}. "
            "Return the complete JSON object starting with { and ending with }."
        )
    )

    reasoning: str = dspy.OutputField(
        desc=(
            "Concise step-by-step reasoning for the evaluation. "
            "For each optimization task: what the rubric requires, what the candidate did, "
            "whether the optimization is correct, and points justification. "
            "Keep each question's reasoning to 2-3 sentences to stay concise."
        )
    )
