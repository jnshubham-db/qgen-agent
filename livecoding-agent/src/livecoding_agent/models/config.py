"""Agent configuration Pydantic models."""

from pydantic import BaseModel, ConfigDict, Field

from .enums import Difficulty
from .dataset import DatasetConfig
from .questions import QuestionConfig, QuestionDifficulty


class AgentConfig(BaseModel):
    """Input configuration for the agent."""

    model_config = ConfigDict(populate_by_name=True)

    dataset: DatasetConfig = Field(
        default_factory=DatasetConfig,
        description="Dataset configuration",
    )
    sql_questions: QuestionConfig = Field(
        default_factory=lambda: QuestionConfig(difficulties=[
            QuestionDifficulty(level=Difficulty.EASY, points=10),
            QuestionDifficulty(level=Difficulty.EASY, points=15),
            QuestionDifficulty(level=Difficulty.MEDIUM, points=25),
            QuestionDifficulty(level=Difficulty.MEDIUM, points=25),
            QuestionDifficulty(level=Difficulty.HARD, points=25),
        ]),
        description="SQL question configuration",
    )
    python_questions: QuestionConfig = Field(
        default_factory=lambda: QuestionConfig(difficulties=[
            QuestionDifficulty(level=Difficulty.EASY, points=25),
            QuestionDifficulty(level=Difficulty.EASY, points=25),
            QuestionDifficulty(level=Difficulty.HARD, points=50),
        ]),
        description="Python question configuration",
    )
    spark_questions: QuestionConfig = Field(
        default_factory=lambda: QuestionConfig(difficulties=[
            QuestionDifficulty(level=Difficulty.MEDIUM, points=100),
        ]),
        description="Spark question configuration",
    )
    use_dataset_for_python: bool = Field(
        default=True,
        description="Whether to use collected dataset rows for Python questions",
    )
    output_dir_local: str = Field(
        default="./output",
        description="Local output directory for notebooks",
        alias="output_dir",
    )
    output_dir_databricks: str = Field(
        default="",
        description="Databricks workspace path to upload notebooks after local generation. If empty, notebooks are only saved locally.",
    )
