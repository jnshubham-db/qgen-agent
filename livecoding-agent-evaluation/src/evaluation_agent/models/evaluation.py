"""Evaluation result models."""

from typing import Optional

from pydantic import BaseModel, Field


class RubricResultItem(BaseModel):
    """Scoring result for a single question in a section."""

    questionNumber: int = Field(description="Question number")
    MaxPoints: float = Field(description="Maximum points available for this question")
    ObtainedPoints: float = Field(description="Points awarded to the candidate")
    gradingCriteria: str = Field(description="The grading criteria used for evaluation")
    Comments: str = Field(description="Detailed comments on why points were awarded or deducted")


class EvaluationQuestionResult(BaseModel):
    """Answers to the evaluation questions for a section."""

    overall_feedback: str = Field(
        alias="Overall feedback",
        description="Overall feedback on the candidate's performance in this section",
    )
    pros_strengths: str = Field(
        alias="Pros/Strengths",
        description="Key strengths demonstrated by the candidate",
    )
    cons_weaknesses: str = Field(
        alias="Cons/Weaknesses",
        description="Key weaknesses or areas for improvement",
    )

    model_config = {"populate_by_name": True}


class SectionEvaluation(BaseModel):
    """Complete evaluation result for a single section."""

    section_name: str = Field(description="Section name (SQL, Python, Spark, Scala)")
    rubric_result: list[RubricResultItem] = Field(
        description="Per-question scoring results",
    )
    evaluation_result: EvaluationQuestionResult = Field(
        description="Answers to evaluation questions",
    )
    reasoning: str = Field(description="Detailed reasoning for the evaluation")
    judge_valid: bool = Field(
        default=False,
        description="Whether the judge accepted this evaluation",
    )
    judge_attempts: int = Field(
        default=0,
        description="Number of judge attempts made",
    )

    @property
    def total_obtained(self) -> float:
        return sum(item.ObtainedPoints for item in self.rubric_result)

    @property
    def total_max(self) -> float:
        return sum(item.MaxPoints for item in self.rubric_result)

    @property
    def percentage(self) -> float:
        total_max = self.total_max
        if total_max == 0:
            return 0.0
        raw_pct = (self.total_obtained / total_max) * 100.0
        return min(raw_pct, 100.0)


class JudgeResult(BaseModel):
    """Result from the judge evaluating an evaluation."""

    valid: bool = Field(description="Whether the evaluation is considered valid")
    comments: str = Field(
        default="",
        description="Comments on why the evaluation is invalid, used for re-evaluation",
    )


class EvaluationSummary(BaseModel):
    """Summary across all sections."""

    overall_feedback: str = Field(
        alias="Overall feedback",
        description="Overall feedback across all sections",
    )
    pros_strengths: str = Field(
        alias="Pros/Strengths",
        description="Combined strengths across all sections",
    )
    cons_weaknesses: str = Field(
        alias="Cons/Weaknesses",
        description="Combined weaknesses across all sections",
    )

    model_config = {"populate_by_name": True}


class EvaluationOutput(BaseModel):
    """Final output of the evaluation agent."""

    summary: EvaluationSummary = Field(description="Overall evaluation summary")
    finalScore: float = Field(description="Weighted final score (0-100)")
    rubricResult: dict[str, list[RubricResultItem]] = Field(
        description="Per-section rubric results keyed by section name",
    )
    sectionResults: dict[str, float] = Field(
        default_factory=dict,
        description="Per-section percentage score (section_name -> score %)",
    )
    section_evaluations: dict[str, SectionEvaluation] = Field(
        default_factory=dict,
        description="Full section evaluations for internal use",
    )

    def to_output_dict(self) -> dict:
        """Convert to the output JSON structure specified by the PRD."""
        return {
            "summary": {
                "Overall feedback": self.summary.overall_feedback,
                "Pros/Strengths": self.summary.pros_strengths,
                "Cons/Weaknesses": self.summary.cons_weaknesses,
            },
            "finalScore": self.finalScore,
            "sectionResults": self.sectionResults,
            "rubricResult": {
                section: [item.model_dump() for item in items]
                for section, items in self.rubricResult.items()
            },
        }
