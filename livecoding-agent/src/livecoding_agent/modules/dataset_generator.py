"""DSPy Module for dataset schema generation."""

import json
from typing import Optional

import dspy

from ..models import (
    ColumnSchema,
    DataIssues,
    DatasetConfig,
    DatasetSchema,
    JoinKeyMapping,
    SkewedKeysConfig,
    TableRelationship,
    TableSchema,
)
from ..signatures import ComplexDatasetSpec


class DatasetGenerator(dspy.Module):
    """Generate dataset schemas using the ComplexDatasetSpec signature.
    
    This module generates clean or intentionally problematic Spark datasets
    designed to power SQL and PySpark optimization interview questions.
    """

    def __init__(self) -> None:
        super().__init__()
        self.generate = dspy.ChainOfThought(ComplexDatasetSpec)

    def forward(
        self,
        config: DatasetConfig,
        complex_dataset: bool = False,
        generate_third_table: bool = False,
        validation_error: str = "",
    ) -> DatasetSchema:
        """Generate a dataset schema based on configuration.
        
        Args:
            config: Dataset configuration with domain, description, row counts
            complex_dataset: If True, inject data quality issues for optimization questions
            generate_third_table: If True, generate an optional auxiliary table
            validation_error: Error message from previous validation attempt (for retry)
            
        Returns:
            DatasetSchema with tables, relationships, and creation code
        """
        return self._from_description(config, complex_dataset, generate_third_table, validation_error)

    def _from_description(
        self,
        config: DatasetConfig,
        complex_dataset: bool = False,
        generate_third_table: bool = False,
        validation_error: str = "",
    ) -> DatasetSchema:
        """Generate dataset from description configuration."""
        # Build the dataset description from config
        dataset_description = config.dataset_description
        
        # If legacy domain field is used, incorporate it
        if config.domain and not dataset_description:
            dataset_description = f"Generate a dataset for {config.domain} domain"
        
        # Add problem statement context if provided
        if config.problem_statement:
            dataset_description = f"{dataset_description}\n\nBusiness Context: {config.problem_statement}"
        
        base_output_path = config.output_path or "/Workspace/Shared/livecoding_datasets"
        
        # If there was a validation error, include it in the description for context
        if validation_error:
            dataset_description = f"{dataset_description}\n\nIMPORTANT: Previous generation failed with error:\n{validation_error}\n\nPlease fix the creation_code to avoid this error."

        result = self.generate(
            dataset_description=dataset_description,
            base_output_path=base_output_path,
            complex_dataset=complex_dataset,
            generate_third_table=generate_third_table,
            large_table_rows=config.large_table_rows,
            small_table_rows=config.small_table_rows,
        )

        # Parse the combined dataset_schema_json
        schema_data = self._parse_schema_json(result.dataset_schema_json)
        
        # Build TableSchema objects from parsed data
        tables = self._build_tables(schema_data, config)
        
        # Build TableRelationship objects from parsed data
        relationships = self._build_relationships(schema_data.get("relationships", []))
        
        # Extract domain from description or use legacy field
        domain = config.domain or self._extract_domain_from_description(config.dataset_description)

        return DatasetSchema(
            tables=tables,
            relationships=relationships,
            domain=domain,
            problem_statement=result.problem_statement,
            creation_code=self._clean_creation_code(result.creation_code),
        )
    
    def _extract_domain_from_description(self, description: str) -> str:
        """Extract a short domain name from the dataset description.
        
        Args:
            description: Free-form dataset description
            
        Returns:
            Short domain identifier for folder naming
        """
        # Simple extraction: take first few meaningful words
        description = description.lower()
        
        # Common domain keywords to look for
        domain_keywords = {
            "movie": "movies",
            "film": "movies",
            "recommendation": "recommendations",
            "food": "food_delivery",
            "delivery": "delivery",
            "restaurant": "restaurants",
            "healthcare": "healthcare",
            "patient": "healthcare",
            "hospital": "healthcare",
            "ecommerce": "ecommerce",
            "e-commerce": "ecommerce",
            "shopping": "ecommerce",
            "order": "orders",
            "finance": "finance",
            "bank": "banking",
            "travel": "travel",
            "flight": "travel",
            "hotel": "travel",
            "education": "education",
            "student": "education",
            "course": "education",
            "logistics": "logistics",
            "shipping": "logistics",
            "inventory": "inventory",
            "social": "social_media",
            "music": "music",
            "game": "gaming",
            "fitness": "fitness",
            "real_estate": "real_estate",
            "property": "real_estate",
        }
        
        for keyword, domain in domain_keywords.items():
            if keyword in description:
                return domain
        
        # Fallback: use first significant word
        words = description.replace("generate", "").replace("dataset", "").replace("for", "").replace("a", "").split()
        if words:
            return words[0].replace(",", "").replace(".", "")[:20]
        
        return "custom"

    def _parse_schema_json(self, schema_json: str) -> dict:
        """Parse the dataset_schema_json output from the signature.
        
        Args:
            schema_json: JSON string containing tables and relationships
            
        Returns:
            Parsed dictionary with tables and relationships
        """
        # Clean potential markdown formatting
        cleaned = schema_json.strip()
        if cleaned.startswith("```json"):
            cleaned = cleaned[7:]
        if cleaned.startswith("```"):
            cleaned = cleaned[3:]
        if cleaned.endswith("```"):
            cleaned = cleaned[:-3]
        cleaned = cleaned.strip()
        
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            # Return a default structure if parsing fails
            return {
                "tables": [
                    {
                        "table_name": "transactions",
                        "table_role": "large",
                        "table_type": "fact",
                        "row_count": 1000000,
                        "description": "Transaction records",
                        "primary_keys": ["transaction_id"],
                        "join_keys": ["user_id"],
                        "columns": [
                            {"name": "transaction_id", "type": "STRING", "nullable": False, "description": "Unique ID"},
                            {"name": "user_id", "type": "STRING", "nullable": False, "description": "User reference"},
                            {"name": "amount", "type": "DECIMAL(10,2)", "nullable": False, "description": "Amount"},
                            {"name": "created_at", "type": "TIMESTAMP", "nullable": False, "description": "Creation time"},
                        ]
                    },
                    {
                        "table_name": "users",
                        "table_role": "small",
                        "table_type": "dimension",
                        "row_count": 10000,
                        "description": "User dimension table",
                        "primary_keys": ["user_id"],
                        "join_keys": ["user_id"],
                        "columns": [
                            {"name": "user_id", "type": "STRING", "nullable": False, "description": "Unique ID"},
                            {"name": "name", "type": "STRING", "nullable": False, "description": "User name"},
                            {"name": "email", "type": "STRING", "nullable": True, "description": "Email address"},
                        ]
                    }
                ],
                "relationships": []
            }

    def _build_tables(self, schema_data: dict, config: DatasetConfig) -> list[TableSchema]:
        """Build TableSchema objects from parsed schema data.
        
        Args:
            schema_data: Parsed schema dictionary
            config: Dataset configuration for row counts
            
        Returns:
            List of TableSchema objects
        """
        tables = []
        for table_data in schema_data.get("tables", []):
            # Determine row count based on table role
            table_role = table_data.get("table_role", "large")
            if table_role == "large":
                row_count = config.large_table_rows
            elif table_role == "small":
                row_count = config.small_table_rows
            else:
                # Optional table - use small table rows by default
                row_count = table_data.get("row_count", config.small_table_rows)
            
            # Build ColumnSchema objects from column data
            columns = []
            for col in table_data.get("columns", []):
                columns.append(ColumnSchema(
                    name=col.get("name", "unknown"),
                    type=col.get("type", "STRING"),
                    nullable=col.get("nullable", True),
                    description=col.get("description", ""),
                    faker_hint=col.get("faker_hint", ""),
                ))
            
            tables.append(TableSchema(
                table_name=table_data.get("table_name", "unknown"),
                columns=columns,
                row_count=row_count,
                description=table_data.get("description", ""),
                table_role=table_data.get("table_role", "large"),
                table_type=table_data.get("table_type", "fact"),
                primary_keys=table_data.get("primary_keys", []),
                join_keys=table_data.get("join_keys", []),
            ))
        
        return tables
    
    def _build_relationships(self, relationships_data: list) -> list[TableRelationship]:
        """Build TableRelationship objects from parsed relationship data.
        
        Args:
            relationships_data: List of relationship dictionaries
            
        Returns:
            List of TableRelationship objects
        """
        relationships = []
        for rel_data in relationships_data:
            # Build join key mappings
            join_keys = []
            for jk in rel_data.get("join_keys", []):
                join_keys.append(JoinKeyMapping(
                    left_column=jk.get("left_column", ""),
                    right_column=jk.get("right_column", ""),
                ))
            
            # Build data issues configuration
            issues_data = rel_data.get("data_issues", {})
            skewed_data = issues_data.get("skewed_keys", {})
            
            data_issues = DataIssues(
                duplicate_keys_ratio=issues_data.get("duplicate_keys_ratio", 0.0),
                null_keys_ratio=issues_data.get("null_keys_ratio", 0.0),
                skewed_keys=SkewedKeysConfig(
                    enabled=skewed_data.get("enabled", False),
                    top_key_share=skewed_data.get("top_key_share", 0.0),
                ),
                requires_salting=issues_data.get("requires_salting", False),
            )
            
            relationships.append(TableRelationship(
                left_table=rel_data.get("left_table", ""),
                right_table=rel_data.get("right_table", ""),
                join_type=rel_data.get("join_type", "inner"),
                join_keys=join_keys,
                relationship=rel_data.get("relationship", "one-to-many"),
                data_issues=data_issues,
            ))
        
        return relationships

    def _clean_creation_code(self, code: str) -> str:
        """Clean the creation code output.
        
        Args:
            code: Raw creation code from the signature
            
        Returns:
            Cleaned code without markdown formatting
        """
        cleaned = code.strip()
        if cleaned.startswith("```python"):
            cleaned = cleaned[9:]
        if cleaned.startswith("```"):
            cleaned = cleaned[3:]
        if cleaned.endswith("```"):
            cleaned = cleaned[:-3]
        return cleaned.strip()
