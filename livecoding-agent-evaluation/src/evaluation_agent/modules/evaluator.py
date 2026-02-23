"""DSPy modules for section evaluation, judging, and summarization."""

import dspy

from ..signatures.sql import SQLEvaluationSignature
from ..signatures.python import PythonEvaluationSignature
from ..signatures.spark import SparkEvaluationSignature
from ..signatures.scala import ScalaEvaluationSignature
from ..signatures.judge import JudgeSignature
from ..signatures.summary import SummarySignature


class SQLEvaluator(dspy.Module):
    """Evaluates SQL notebook against rubric."""

    def __init__(self):
        super().__init__()
        self.evaluate = dspy.ChainOfThought(SQLEvaluationSignature)

    def forward(self, notebook: str, rubric: str, evaluation_questions: str, comments: str = "") -> dspy.Prediction:
        return self.evaluate(
            notebook=notebook,
            rubric=rubric,
            evaluation_questions=evaluation_questions,
            comments=comments,
        )


class PythonEvaluator(dspy.Module):
    """Evaluates Python notebook against rubric."""

    def __init__(self):
        super().__init__()
        self.evaluate = dspy.ChainOfThought(PythonEvaluationSignature)

    def forward(self, notebook: str, rubric: str, evaluation_questions: str, comments: str = "") -> dspy.Prediction:
        return self.evaluate(
            notebook=notebook,
            rubric=rubric,
            evaluation_questions=evaluation_questions,
            comments=comments,
        )


class SparkEvaluator(dspy.Module):
    """Evaluates Spark/Optimization notebook against rubric."""

    def __init__(self):
        super().__init__()
        self.evaluate = dspy.ChainOfThought(SparkEvaluationSignature)

    def forward(self, notebook: str, rubric: str, evaluation_questions: str, comments: str = "") -> dspy.Prediction:
        return self.evaluate(
            notebook=notebook,
            rubric=rubric,
            evaluation_questions=evaluation_questions,
            comments=comments,
        )


class ScalaEvaluator(dspy.Module):
    """Evaluates Scala notebook against rubric."""

    def __init__(self):
        super().__init__()
        self.evaluate = dspy.ChainOfThought(ScalaEvaluationSignature)

    def forward(self, notebook: str, rubric: str, evaluation_questions: str, comments: str = "") -> dspy.Prediction:
        return self.evaluate(
            notebook=notebook,
            rubric=rubric,
            evaluation_questions=evaluation_questions,
            comments=comments,
        )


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


SECTION_EVALUATORS = {
    "SQL": SQLEvaluator,
    "Python": PythonEvaluator,
    "Spark": SparkEvaluator,
    "Scala": ScalaEvaluator,
}
