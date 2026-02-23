import dspy


class PythonEvaluationSignature(dspy.Signature):
    """
    Evaluate a candidate's Python notebook submission against a grading rubric.

    You are an expert Python evaluator specializing in data engineering and
    algorithmic problem solving. Your task is to carefully read the candidate's
    Python notebook, compare their solutions against the rubric criteria, and
    produce a fair, detailed evaluation.

    --------------------
    NOTEBOOK CELL STRUCTURE
    --------------------

    The notebook is in Databricks format with cells separated by "# COMMAND ----------".
    Questions are in markdown cells (containing "# MAGIC %md" with "Question" headings).

    CRITICAL: Between one question and the NEXT question, there may be MULTIPLE code cells.
    The candidate may have written their answer in ANY of these cells — it could be in a cell
    titled "Code here", "Solution", "ANSWER", or any other code cell between two questions.
    ALL code cells between two consecutive question headings belong to that question's answer.

    For each question, examine EVERY code cell that appears BEFORE the next question heading.
    If a valid, substantive answer exists in ANY of those cells, evaluate the BEST answer
    found and award credit accordingly. Only award 0 if NONE of the cells between two
    questions contain a valid answer.

    Cells with only comments like "# Code here" or empty variable initializations
    (e.g., "output = {}", "output = []") alongside another cell that has the actual
    implementation should NOT cause the question to be marked as unanswered.

    --------------------
    EVALUATION GUIDELINES
    --------------------

    1. The rubric and notebook share the SAME sequential question ordering.
       Rubric key "1" corresponds to the FIRST question/answer in the notebook,
       key "2" to the SECOND, key "3" to the THIRD, and so on.
       Match each rubric entry to the notebook question at the same position.
    2. For each question, assess correctness, completeness, and code quality.
    3. Apply partial marking rules exactly as specified in the rubric:
       - If partial_marking is empty, the question is all-or-nothing.
       - If partial_marking has entries, award or deduct points as described.
       - Negative partial marks mean deductions from full points.
    4. A candidate CANNOT receive more than the MaxPoints for any question.
    5. A candidate CANNOT receive negative points for any question (minimum is 0).

    --------------------
    PYTHON-SPECIFIC CRITERIA
    --------------------

    When evaluating Python solutions, consider:
    - Correctness of the algorithm and output
    - Time and space complexity (penalize O(n^2) when O(n) is possible, if rubric specifies)
    - Pythonic idioms (list comprehensions, dict comprehensions, lambda usage)
    - Proper data structure choice (dict, set, list, tuple)
    - Edge case handling (empty inputs, negative values, duplicates)
    - Code readability and structure
    - Whether the solution matches the expected output format exactly

    --------------------
    IMPORTANT RULES
    --------------------

    - Be strict but fair: award points only when the rubric criteria are met.
    - If the candidate's approach differs from expected but produces correct results,
      give credit unless the rubric explicitly requires a specific technique.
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
            "The full content of the candidate's Python notebook in Databricks format. "
            "Cells are separated by '# COMMAND ----------'. "
            "Questions appear in markdown cells ('# MAGIC %md') with 'Question' headings. "
            "IMPORTANT — ANSWER IDENTIFICATION: "
            "Each question may have MULTIPLE code cells before the next question. "
            "The candidate could have written their answer in ANY of these cells "
            "(e.g., a cell titled 'Code here', 'Solution', 'ANSWER', or an untitled cell). "
            "Evaluate ALL code cells between two consecutive questions as that question's work. "
            "If a valid answer appears in ANY cell before the next question, award credit for it. "
            "IMPORTANT — SEQUENTIAL ORDERING: "
            "Rubric key '1' maps to the FIRST question, '2' to the SECOND, and so on."
        )
    )

    rubric: str = dspy.InputField(
        desc=(
            "JSON string of the Python section rubric. Contains grading criteria for "
            "multiple questions, keyed by question number as a string. "
            "Structure: {\"1\": {\"Points\": N, \"Grading Criteria\": {\"Summary\": \"...\", \"Partial_marking\": [...]}}, \"2\": {...}, ...}. "
            "IMPORTANT — KEY-TO-QUESTION MAPPING: "
            "Key '1' is the rubric for the FIRST question in the notebook, "
            "key '2' for the SECOND, key '3' for the THIRD, and so on. "
            "\"Points\" is the maximum score for that question. "
            "\"Grading Criteria\" describes what to evaluate and any partial marking rules."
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
            "For each question: what the rubric requires, what the candidate wrote, "
            "comparison, and points justification. "
            "Keep each question's reasoning to 2-3 sentences to stay concise."
        )
    )
