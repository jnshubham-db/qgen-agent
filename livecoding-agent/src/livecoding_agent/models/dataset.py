"""Dataset-related Pydantic models."""

from typing import Optional

from pydantic import BaseModel, Field


class ColumnSchema(BaseModel):
    """Schema for a single column in a table.
    
    Matches the ComplexDatasetSpec signature output format.
    """
    
    name: str = Field(description="Column name")
    type: str = Field(default="STRING", description="Spark SQL data type")
    nullable: bool = Field(default=True, description="Whether the column can be null")
    description: str = Field(default="", description="Description of the column")
    faker_hint: str = Field(
        default="",
        description="Faker provider or generation rule for synthetic data"
    )


class SkewedKeysConfig(BaseModel):
    """Configuration for skewed/hot keys in data issues."""
    
    enabled: bool = Field(default=False, description="Whether skewed keys are present")
    top_key_share: float = Field(
        default=0.0,
        description="Percentage of rows with the hot key"
    )


class DataIssues(BaseModel):
    """Data quality issues for a relationship (complex datasets).
    
    Used when complex_dataset=true to inject realistic issues.
    """
    
    duplicate_keys_ratio: float = Field(
        default=0.0,
        description="Ratio of duplicate keys (0.0 = clean)"
    )
    null_keys_ratio: float = Field(
        default=0.0,
        description="Ratio of null keys (0.0 = clean)"
    )
    skewed_keys: SkewedKeysConfig = Field(
        default_factory=SkewedKeysConfig,
        description="Skewed/hot key configuration"
    )
    requires_salting: bool = Field(
        default=False,
        description="Whether salting is required for optimization"
    )


class JoinKeyMapping(BaseModel):
    """Mapping of join keys between two tables."""
    
    left_column: str = Field(description="Column name in left table")
    right_column: str = Field(description="Column name in right table")


class TableRelationship(BaseModel):
    """Relationship between two tables.
    
    Matches the ComplexDatasetSpec signature output format.
    """
    
    left_table: str = Field(description="Name of the left table in the join")
    right_table: str = Field(description="Name of the right table in the join")
    join_type: str = Field(
        default="inner",
        description="Join type: 'inner', 'left', or 'right'"
    )
    join_keys: list[JoinKeyMapping] = Field(
        default_factory=list,
        description="List of join key mappings"
    )
    relationship: str = Field(
        default="one-to-many",
        description="Relationship type: 'one-to-many', 'many-to-one', 'one-to-one'"
    )
    data_issues: DataIssues = Field(
        default_factory=DataIssues,
        description="Data quality issues for this relationship"
    )


class TableSchema(BaseModel):
    """Schema for a single table.
    
    Matches the ComplexDatasetSpec signature output format.
    """

    table_name: str = Field(description="Name of the table")
    columns: list[ColumnSchema] = Field(
        default_factory=list,
        description="List of column definitions"
    )
    row_count: int = Field(default=10000, description="Number of rows")
    description: str = Field(default="", description="Description of the table")
    table_role: str = Field(
        default="large",
        description="Role of the table: 'large' (fact), 'small' (dimension), or 'optional'"
    )
    table_type: str = Field(
        default="fact",
        description="Type of table: 'fact', 'dimension', 'event', 'bridge'"
    )
    primary_keys: list[str] = Field(
        default_factory=list,
        description="List of primary key column names"
    )
    join_keys: list[str] = Field(
        default_factory=list,
        description="List of join key column names"
    )
    
    def get_columns_dict(self) -> list[dict]:
        """Get columns as list of dicts for backward compatibility."""
        return [col.model_dump() for col in self.columns]


class DatasetSchema(BaseModel):
    """Generated or provided dataset schema with multiple tables.
    
    Matches the ComplexDatasetSpec signature output format.
    """

    tables: list[TableSchema] = Field(
        description="List of tables in the dataset"
    )
    relationships: list[TableRelationship] = Field(
        default_factory=list,
        description="Join relationships between tables with data issues",
    )
    domain: str = Field(description="Domain of the dataset")
    problem_statement: str = Field(
        default="",
        description="Business context/problem statement for the dataset",
    )
    creation_code: Optional[str] = Field(
        default=None,
        description="PySpark code to create and populate the tables",
    )

    def format_for_llm(self, max_columns: int = 10) -> str:
        """Format schema as a compact string for LLM context.
        
        Args:
            max_columns: Maximum columns to include per table
            
        Returns:
            Formatted schema string
        """
        lines = []
        for table in self.tables:
            cols = ", ".join(
                f"{c.name} {c.type}"
                for c in table.columns[:max_columns]
            )
            lines.append(f"Table {table.table_name}: ({cols})")
        return "\n".join(lines)
    
    def format_schema_json(self) -> str:
        """Format schema as JSON for signature input.
        
        Returns:
            JSON string matching the signature's dataset_schema format
        """
        import json
        
        tables_list = []
        for t in self.tables:
            # Build schema dict from columns
            schema_dict = {col.name: col.type for col in t.columns}
            
            tables_list.append({
                t.table_name: {
                    "schema": schema_dict,
                    "primary_keys": t.primary_keys,
                    "join_keys": t.join_keys,
                    "dataset_path": f"/datasets/{t.table_name}",
                    "context": t.description,
                }
            })
        
        return json.dumps(tables_list, indent=2)


class DatasetConfig(BaseModel):
    """Configuration for dataset generation.
    
    Uses free-form text input to describe the desired dataset.
    Example: "Generate dataset for a movie recommendation engine with users, movies, and ratings"
    """

    dataset_description: str = Field(
        default="Generate an e-commerce dataset with customers, orders, and products",
        description=(
            "Free-form text description of the dataset to generate. "
            "This can be a chat-like input describing the business domain and data needs. "
            "Examples:\n"
            "- 'Generate dataset for a movie recommendation engine'\n"
            "- 'Create data for a food delivery app with restaurants, orders, and drivers'\n"
            "- 'Build a healthcare dataset with patients, appointments, and doctors'"
        ),
    )
    problem_statement: Optional[str] = Field(
        default=None,
        description=(
            "Optional business context or interview problem statement. "
            "If not provided, will be generated based on dataset_description."
        ),
    )
    large_table_rows: int = Field(
        default=10000000,
        description="Row count for large (fact) table",
    )
    small_table_rows: int = Field(
        default=10000,
        description="Row count for small (dimension) table",
    )
    output_path: str = Field(
        default="/Volumes/livecoding_agent/livecoding_agent/qgen_data/datasets",
        description="Databricks volume path where datasets will be saved as CSV (derived from volume_base_path)",
    )
    
    # Legacy field for backward compatibility (deprecated)
    domain: Optional[str] = Field(
        default=None,
        description="DEPRECATED: Use dataset_description instead. Legacy domain field.",
    )
    
    # Dataset generation options (passed from UI)
    complex_dataset: bool = Field(
        default=False,
        description="If True, inject data quality issues for optimization questions",
    )
    generate_third_table: bool = Field(
        default=False,
        description="If True, generate an optional auxiliary table",
    )
