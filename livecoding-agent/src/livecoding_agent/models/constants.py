"""Difficulty matrices and constants for the livecoding agent."""

# SQL Difficulty Matrix
SQL_DIFFICULTY_MATRIX = {
    "easy": [
        "Aggregation with GROUP BY and HAVING",
        "Basic joins with NULL handling",
        "Basic window functions (ROW_NUMBER, RANK)",
        "Join with duplicate data awareness",
    ],
    "medium": [
        "Deduplication using window functions",
        "GROUP BY combined with window functions",
        "Many-to-many joins with explode logic",
        "Handling duplicate amplification in multi-table joins",
    ],
    "hard": [
        "Complex window logic (LAG, LEAD) for consecutive patterns",
        "Advanced ranking with tie handling",
        "Multi-stage aggregation pipelines",
        "Data correctness under scale (avoiding row explosion)",
    ],
}

# Python Difficulty Matrix
PYTHON_DIFFICULTY_MATRIX = {
    "easy": [
        "Lists, loops, conditionals",
        "Dictionaries and counting patterns",
        "String manipulation",
        "Basic functions with edge cases",
    ],
    "medium": [
        "Sets, hash maps, and performance optimization",
        "Recursion vs iteration",
        "Sorting with custom keys",
        "Data cleaning and merging logic",
    ],
    "hard": [
        "Sliding window and time complexity",
        "Stateful logic (consecutive events)",
        "In-memory aggregation",
        "Clean code and scalability design",
    ],
}

# Spark Difficulty Matrix
SPARK_DIFFICULTY_MATRIX = {
    "easy": [
        "Predicate Pushdown",
        "Column Pruning",
        "Schema on Read",
        "Basic Broadcast Join",
    ],
    "medium": [
        "Join Strategy optimization",
        "UDF Elimination",
        "withColumn Overuse fix",
        "Cache/Persist strategy",
    ],
    "hard": [
        "Skew Handling with salting",
        "Pre-Aggregation before joins",
        "Shuffle Reduction",
        "Complex write optimization with partitioning",
    ],
}
