"""Rubric models for parsing grading criteria JSON files."""

from typing import Optional

from pydantic import BaseModel, Field


class PartialMarking(BaseModel):
    """A single partial marking rule within a grading criterion."""

    points: Optional[float] = Field(
        default=None,
        description="Points awarded or deducted for this partial criterion",
    )
    summary: str = Field(
        description="Description of the partial marking criterion",
    )


class GradingCriteria(BaseModel):
    """Grading criteria for a single question."""

    Summary: str = Field(description="Summary of the grading criterion")
    Partial_marking: list[PartialMarking] = Field(
        default_factory=list,
        description="List of partial marking rules",
    )


class RubricItem(BaseModel):
    """A single question's rubric entry."""

    Points: float = Field(description="Maximum points for this question")
    Grading_Criteria: GradingCriteria = Field(
        alias="Grading Criteria",
        description="Grading criteria including summary and partial marking",
    )

    model_config = {"populate_by_name": True}


class RubricSection(BaseModel):
    """A section of the rubric (e.g., SQL, Python, Spark, Scala)."""

    questions: dict[str, RubricItem] = Field(
        description="Mapping of question number (as string) to rubric item",
    )

    @property
    def total_points(self) -> float:
        return sum(item.Points for item in self.questions.values())


class Rubric(BaseModel):
    """Complete rubric parsed from a JSON file.

    A rubric always has SQL and Spark sections, plus either Python or Scala.
    """

    SQL: RubricSection
    Spark: RubricSection
    Python: Optional[RubricSection] = None
    Scala: Optional[RubricSection] = None

    @property
    def has_python(self) -> bool:
        return self.Python is not None

    @property
    def has_scala(self) -> bool:
        return self.Scala is not None

    @property
    def third_section_name(self) -> str:
        """Return 'Python' or 'Scala' depending on which is present."""
        return "Python" if self.has_python else "Scala"

    @property
    def third_section(self) -> RubricSection:
        """Return the Python or Scala section."""
        if self.Python is not None:
            return self.Python
        if self.Scala is not None:
            return self.Scala
        raise ValueError("Rubric has neither Python nor Scala section")

    @property
    def sections(self) -> dict[str, RubricSection]:
        """Return all present sections as a dict."""
        result: dict[str, RubricSection] = {"SQL": self.SQL, "Spark": self.Spark}
        if self.Python is not None:
            result["Python"] = self.Python
        if self.Scala is not None:
            result["Scala"] = self.Scala
        return result

    @classmethod
    def from_dict(cls, data: dict) -> "Rubric":
        """Parse a rubric from a raw JSON dict.

        The JSON has section names as top-level keys, each mapping
        question numbers (as strings) to rubric items.
        """
        sections = {}
        for section_name in ("SQL", "Spark", "Python", "Scala"):
            if section_name in data:
                items = {
                    qnum: RubricItem.model_validate(qdata)
                    for qnum, qdata in data[section_name].items()
                }
                sections[section_name] = RubricSection(questions=items)

        return cls(**sections)
