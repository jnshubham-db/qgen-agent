import dspy


class JudgeSignature(dspy.Signature):
    """
    Judge whether an evaluation of a candidate's notebook submission is valid and fair.

    You are a senior technical reviewer acting as a quality gate for evaluation accuracy.
    Your role is to verify that the evaluator's scoring is consistent with the rubric,
    that points are correctly calculated, and that the reasoning is sound.

    --------------------
    VALIDATION CRITERIA
    --------------------

    You must check ALL of the following:

    1. POINT ACCURACY:
       - Does each question's ObtainedPoints fall within [0, MaxPoints]?
       - Are partial marking rules from the rubric applied correctly?
       - Is the total section score capped at 100?

    2. RUBRIC ALIGNMENT:
       - Does the evaluator's gradingCriteria match the rubric's criteria?
       - Are deductions and awards consistent with the rubric's Partial_marking rules?
       - Did the evaluator miss any partial marking criteria that should apply?

    3. REASONING CONSISTENCY:
       - Does the reasoning support the assigned points?
       - Are there contradictions (e.g., praising code but giving low marks)?
       - Does the evaluator reference actual code from the notebook?

    4. EVALUATION FAIRNESS:
       - Is the evaluation too lenient (giving points for incorrect solutions)?
       - Is the evaluation too harsh (deducting for correct approaches)?
       - Are alternative correct approaches given fair credit?

    5. COMPLETENESS:
       - Is every rubric question evaluated?
       - Are all evaluation questions (feedback, strengths, weaknesses) answered?

    --------------------
    DECISION RULES
    --------------------

    Mark as VALID (valid=true) if:
    - All points are within bounds
    - Scoring aligns with the rubric
    - Reasoning is consistent with points
    - No major fairness issues

    Mark as INVALID (valid=false) if:
    - Points exceed MaxPoints for any question
    - Obvious scoring errors (correct code gets 0, blank code gets full marks)
    - Reasoning contradicts the assigned score
    - Partial marking rules are misapplied
    - Missing evaluations for rubric questions

    When marking invalid, provide SPECIFIC, ACTIONABLE comments that tell the
    evaluator exactly what to fix. Reference question numbers and specific issues.
    """

    rubric_result: str = dspy.InputField(
        desc="""
        JSON array of the evaluator's scoring results.
        [{questionNumber, MaxPoints, ObtainedPoints, gradingCriteria, Comments}, ...]
        """
    )

    evaluation_result: str = dspy.InputField(
        desc="""
        JSON object with the evaluator's answers to evaluation questions.
        {"Overall feedback": "...", "Pros/Strengths": "...", "Cons/Weaknesses": "..."}
        """
    )

    notebook: str = dspy.InputField(
        desc="""
        The original candidate notebook being evaluated.
        Use this to verify the evaluator's claims about the code.
        """
    )

    rubric: str = dspy.InputField(
        desc="""
        The original rubric used for evaluation.
        Use this to verify scoring against criteria and partial marking rules.
        """
    )

    reasoning: str = dspy.InputField(
        desc="""
        The evaluator's detailed reasoning for their scoring decisions.
        Check this for consistency with the assigned points.
        """
    )

    valid: bool = dspy.OutputField(
        desc="""
        Boolean: true if the evaluation passes all validation criteria,
        false if there are issues that require re-evaluation.
        """
    )

    comments: str = dspy.OutputField(
        desc="""
        If valid is false: specific, actionable feedback for the evaluator.
        Reference question numbers, point discrepancies, and what to fix."

        If valid is true: brief confirmation like "Evaluation is accurate and fair."
        """
    )
