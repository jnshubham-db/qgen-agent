"""DSPy modules for section evaluation, judging, and summarization."""

import dspy

from ..signatures.sql import SQLEvaluationSignature
from ..signatures.python import PythonEvaluationSignature
from ..signatures.spark import SparkEvaluationSignature
from ..signatures.scala import ScalaEvaluationSignature
from ..signatures.judge import JudgeSignature
from ..signatures.summary import SummarySignature


class SectionEvaluator(dspy.Module):
    """Evaluates a notebook section against its rubric using a given DSPy signature."""

    def __init__(self, signature):
        super().__init__()
        self.evaluate = dspy.ChainOfThought(signature)

    def forward(self, notebook: str, rubric: str, evaluation_questions: str, comments: str = "") -> dspy.Prediction:
        return self.evaluate(
            notebook=notebook,
            rubric=rubric,
            evaluation_questions=evaluation_questions,
            comments=comments,
        )


SECTION_SIGNATURES = {
    "SQL": SQLEvaluationSignature,
    "Python": PythonEvaluationSignature,
    "Spark": SparkEvaluationSignature,
    "Scala": ScalaEvaluationSignature,
}


class EvaluationJudge(dspy.Module):
    """Judges whether an evaluation is valid and fair."""

    def __init__(self):
        super().__init__()
        self.judge = dspy.ChainOfThought(JudgeSignature)

    def forward(
        self,
        rubric_result: str,
        evaluation_result: str,
        notebook: str,
        rubric: str,
        reasoning: str,
    ) -> dspy.Prediction:
        return self.judge(
            rubric_result=rubric_result,
            evaluation_result=evaluation_result,
            notebook=notebook,
            rubric=rubric,
            reasoning=reasoning,
        )


class EvaluationSummarizer(dspy.Module):
    """Synthesizes all section evaluations into a cohesive summary."""

    def __init__(self):
        super().__init__()
        self.summarize = dspy.ChainOfThought(SummarySignature)

    def forward(self, evaluation_results: str) -> dspy.Prediction:
        return self.summarize(evaluation_results=evaluation_results)
