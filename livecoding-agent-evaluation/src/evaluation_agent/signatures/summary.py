import dspy


class SummarySignature(dspy.Signature):
    """
    Synthesize evaluation results from all sections into a brief summary.

    You are a senior technical interviewer writing a final assessment report.
    Given the individual evaluation results from SQL, Python/Scala, and Spark
    sections, produce a concise unified summary.

    --------------------
    SUMMARY GUIDELINES
    --------------------

    1. OVERALL FEEDBACK (max 3 sentences):
       - Holistic assessment of technical abilities across all sections.
       - Note strongest and weakest areas, and readiness for the role.

    2. STRENGTHS (max 3 sentences):
       - Key technical skills demonstrated well, with concrete examples.
       - Group related strengths rather than listing individually.

    3. WEAKNESSES (max 3 sentences):
       - Most impactful gaps in knowledge or skills.
       - Reference concrete issues from the evaluations.

    --------------------
    IMPORTANT RULES
    --------------------

    - Each section (Overall feedback, Strengths, Weaknesses) MUST be at most
      3 sentences. Be direct and specific — no filler.
    - Do NOT simply concatenate individual section feedback.
    - Synthesize and find cross-cutting themes.
    - Be professional and constructive in tone.

    --------------------
    OUTPUT FORMAT (CRITICAL)
    --------------------

    The summary field MUST contain a valid JSON object — NEVER leave it empty.
    Return the complete JSON object starting with { and ending with }.
    """

    evaluation_results: str = dspy.InputField(
        desc=(
            "JSON object containing all section evaluation results. "
            "Each section has rubric_result (per-question scores), "
            "evaluation_result (feedback), and score (percentage). "
            "Use these to synthesize a cross-section summary."
        )
    )

    summary: str = dspy.OutputField(
        desc=(
            "CRITICAL: This field MUST contain a valid JSON object — NEVER leave it empty. "
            "JSON object with exactly three keys. EACH value MUST be at most 3 sentences: "
            "{\"Overall feedback\": \"max 3 sentences...\", "
            "\"Pros/Strengths\": \"max 3 sentences...\", "
            "\"Cons/Weaknesses\": \"max 3 sentences...\"}. "
            "Be concise and specific. Return the complete JSON object starting with { and ending with }."
        )
    )
