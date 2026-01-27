"""Enum definitions for the livecoding agent."""

from enum import Enum


class Difficulty(str, Enum):
    """Difficulty levels for interview questions.
    
    Uses easy/medium/hard naming to match signature inputs.
    """

    EASY = "easy"      # Core concepts
    MEDIUM = "medium"  # Advanced concepts
    HARD = "hard"      # Expert concepts
    
    # Legacy aliases for backward compatibility
    LEVEL1 = "easy"
    LEVEL2 = "medium"
    LEVEL3 = "hard"


class Domain(str, Enum):
    """DEPRECATED: Domain categories for datasets.
    
    This enum is deprecated. Use free-form text in DatasetConfig.dataset_description instead.
    Example: "Generate dataset for a movie recommendation engine"
    
    Kept for backward compatibility only.
    """

    FINANCE = "finance"
    ECOMMERCE = "ecommerce"
    TRAVEL = "travel"
    HEALTHCARE = "healthcare"
    EDUCATION = "education"
    LOGISTICS = "logistics"
