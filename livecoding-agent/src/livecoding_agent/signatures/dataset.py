import dspy


class ComplexDatasetSpec(dspy.Signature):
    """
    Generate clean or intentionally problematic Spark datasets
    designed to power SQL and PySpark optimization interview questions.

    ALL data MUST be generated using Spark-native operations.
    Driver-side loops or per-row Python generation are forbidden.
    
    DATASET DESCRIPTION HANDLING:
    - The dataset_description is a free-form text input from the user
    - It describes what kind of dataset they want (e.g., "movie recommendation engine")
    - You must interpret this description to design appropriate tables and relationships
    - Extract the business domain, entities, and relationships from the description
    """

    # ---------- INPUTS ----------

    dataset_description: str = dspy.InputField(
        desc=(
            "Free-form text description of the dataset to generate. "
            "This is a user's natural language request like:\n"
            "- 'Generate dataset for a movie recommendation engine with users, movies, and ratings'\n"
            "- 'Create data for a food delivery app'\n"
            "- 'Build a healthcare dataset with patients and appointments'\n"
            "\n"
            "Interpret this description to:\n"
            "1. Identify the business domain\n"
            "2. Determine what tables/entities are needed\n"
            "3. Define appropriate columns and relationships\n"
            "4. Generate realistic synthetic data patterns"
        )
    )

    base_output_path: str = dspy.InputField(
        desc=(
            "Base filesystem or table path. "
            "All generated tables MUST be written to: <base_output_path>/<table_name>"
        )
    )

    complex_dataset: bool = dspy.InputField(
        desc=(
            "If true, inject realistic data quality and performance issues "
            "requiring Spark optimizations. "
            "If false, generate a clean, well-modeled dataset."
        ),
        default=False
    )

    generate_third_table: bool = dspy.InputField(
        desc=(
            "Whether to generate ONE optional auxiliary table "
            "that increases join or aggregation complexity"
        ),
        default=False
    )

    large_table_rows: int = dspy.InputField(
        desc="Target row count for the large (fact) table",
        default=1_000_000
    )

    small_table_rows: int = dspy.InputField(
        desc="Target row count for the small (dimension) table (broadcastable)",
        default=10_000
    )

    # ---------- OUTPUTS ----------

    problem_statement: str = dspy.OutputField(
        desc="One-paragraph business context describing what the dataset represents"
    )

    dataset_schema_json: str = dspy.OutputField(
        desc="""
AUTHORITATIVE dataset specification.

FORMAT:
{
  "tables": [
    {
      "table_name": "string",
      "table_role": "large|small|optional",
      "table_type": "fact|dimension|event|bridge",
      "row_count": int,
      "description": "string",

      "primary_keys": ["column1", "column2"],
      "join_keys": ["columnX", "columnY"],

      "columns": [
        {
          "name": "string",
          "type": "spark sql type",
          "nullable": true|false,
          "description": "string",
          "spark_generation_rule": {
            "method": "range|rand|uuid|expr|lookup",
            "expression": "spark sql expression",
            "distribution": "uniform|skewed|zipf|hot_key",
            "notes": "human-readable intent"
          }
        }
      ]
    }
  ],

  "relationships": [
    {
      "left_table": "string",
      "right_table": "string",
      "join_type": "inner|left|right",

      "join_keys": [
        {
          "left_column": "string",
          "right_column": "string"
        }
      ],

      "relationship": "one-to-many|many-to-one|one-to-one",

      "data_issues": {
        "duplicate_keys_ratio": float,
        "null_keys_ratio": float,
        "skewed_keys": {
          "enabled": true|false,
          "top_key_share": float
        },
        "requires_salting": true|false
      }
    }
  ]
}

GLOBAL RULES:
- ALWAYS generate:
  - exactly ONE large table (fact)
  - exactly ONE small table (dimension, broadcastable)
- Generate at most ONE optional table if generate_third_table=true
- Each table MUST have 5–10 columns
- Each table MUST include:
  - at least one primary key
  - at least one join key (unless optional lookup table)
  - at least one numeric column
  - at least one date or timestamp column (where meaningful)

CLEAN DATASET RULES (complex_dataset=false):
- primary_keys uniquely identify rows
- duplicate_keys_ratio = 0
- null_keys_ratio = 0
- skewed_keys.enabled = false
- requires_salting = false

COMPLEX DATASET RULES (complex_dataset=true):
- Introduce realistic, FIXABLE data issues:
  - duplicate join keys
  - nullable foreign keys
  - skewed or hot keys
- All issues MUST be explicitly declared in data_issues
- Dataset must remain logically consistent and joinable
"""
    )

    creation_code: str = dspy.OutputField(
        desc="""
Generate COMPLETE executable PySpark code.

STRICT OUTPUT RULES (VIOLATION = FAILURE):
- OUTPUT ONLY executable Python code
- NO markdown, NO explanations, NO docstrings
- DO NOT use code fences or backticks
- DO NOT create SparkSession (spark is already available)
- DO NOT use Faker or Python loops for row generation
- DO NOT collect data to driver
- DO NOT read from external sources

CODE REQUIREMENTS:
- Use pyspark.sql.types for schema definitions
- Use spark.range() as the row source
- Use Spark SQL functions only:
  - rand(), uuid(), expr(), when(), array(), element_at()
- Apply skew, nulls, duplicates ONLY if complex_dataset=true
- Use broadcast joins for small tables when appropriate
- Generate data STRICTLY following dataset_schema_json
- Apply data_issues ONLY when complex_dataset=true

WRITE REQUIREMENTS:
- Each table MUST be written as CSV:
  df.write.mode("overwrite")
    .option("header", "true")
    .csv(f"{base_output_path}/{table_name}")

DATA INTEGRITY RULES:
- Large table ≈ large_table_rows
- Small table ≈ small_table_rows
- Foreign key references must reflect declared issues
"""
    )
