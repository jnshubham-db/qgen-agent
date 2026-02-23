"""Core agent class for MLflow Model Serving compatibility.

This module provides a clean callable entrypoint for the LiveCoding Agent,
separating the agent logic from the CLI for model serving deployment.
"""

from pathlib import Path
from typing import Any, Optional

from .config import configure_dspy
from .graph.workflow import compile_workflow, create_workflow
from .graph.state import create_initial_state
from .models import AgentConfig, AgentOutput
from .notebook import NotebookExporter


class LiveCodingAgent:
    """Live Coding Notebook Generator Agent.
    
    This class provides a clean interface for running the agent,
    suitable for both CLI usage and MLflow Model Serving deployment.
    
    Attributes:
        config: Agent configuration dictionary or AgentConfig
        graph: Compiled LangGraph workflow
    """
    
    def __init__(self, config: Optional[dict] = None) -> None:
        """Initialize the agent.
        
        Args:
            config: Optional configuration dictionary. If not provided,
                    uses default configuration.
        """
        self._config_dict = config or {}
        self._graph = None
        self._lm = None
    
    @property
    def graph(self):
        """Get or compile the LangGraph workflow."""
        if self._graph is None:
            self._graph = compile_workflow()
        return self._graph
    
    def _ensure_configured(self) -> None:
        """Ensure DSPy is configured before running."""
        if self._lm is None:
            self._lm = configure_dspy()
    
    def run(self, input_data: dict) -> dict:
        """Run the agent with the given input.
        
        This is the main entry point for model serving.
        
        Args:
            input_data: Dictionary containing:
                - config: Optional AgentConfig dict override
                - output_dir: Optional output directory
                
        Returns:
            Dictionary containing:
                - success: Whether generation succeeded
                - notebooks: List of generated notebook info
                - sections: Results for each section (SQL, Python, Spark)
                - error: Error message if failed
        """
        self._ensure_configured()
        
        # Merge input config with default config
        config_dict = {**self._config_dict, **input_data.get("config", {})}
        output_dir = input_data.get("output_dir", "./output")
        
        try:
            # Create AgentConfig from dict
            agent_config = AgentConfig(**config_dict) if config_dict else AgentConfig()
            
            # Create initial state
            initial_state = create_initial_state(agent_config)
            
            # Run the workflow
            final_state = self.graph.invoke(initial_state)
            
            # Export notebooks
            exporter = NotebookExporter(output_dir=Path(output_dir))
            
            if final_state.get("dataset_schema") and final_state.get("sql", {}).get("questions"):
                from .models import SectionOutput
                
                sql_output = SectionOutput(
                    section_name="SQL",
                    questions=final_state["sql"]["questions"],
                    validation_passed=final_state["sql"]["validation_passed"],
                    retry_count=final_state["sql"]["retry_count"],
                )
                python_output = SectionOutput(
                    section_name="Python",
                    questions=final_state["python"]["questions"],
                    validation_passed=final_state["python"]["validation_passed"],
                    retry_count=final_state["python"]["retry_count"],
                )
                spark_output = SectionOutput(
                    section_name="Spark",
                    questions=final_state["spark"]["questions"],
                    validation_passed=final_state["spark"]["validation_passed"],
                    retry_count=final_state["spark"]["retry_count"],
                )
                
                notebooks, _metadata_csv, rubric_json = exporter.export_all(
                    schema=final_state["dataset_schema"],
                    sql_output=sql_output,
                    python_output=python_output,
                    spark_output=spark_output,
                )
                
                written_paths = exporter.write_notebooks(
                    notebooks, rubric_json=rubric_json,
                )
                
                return {
                    "success": final_state.get("success", False),
                    "notebooks": [str(p) for p in written_paths],
                    "sections": {
                        "sql": {
                            "passed": sql_output.validation_passed,
                            "questions": len(sql_output.questions),
                            "retries": sql_output.retry_count,
                        },
                        "python": {
                            "passed": python_output.validation_passed,
                            "questions": len(python_output.questions),
                            "retries": python_output.retry_count,
                        },
                        "spark": {
                            "passed": spark_output.validation_passed,
                            "questions": len(spark_output.questions),
                            "retries": spark_output.retry_count,
                        },
                    },
                    "error": None,
                }
            else:
                return {
                    "success": False,
                    "notebooks": [],
                    "sections": {},
                    "error": "Failed to generate content",
                }
                
        except Exception as e:
            return {
                "success": False,
                "notebooks": [],
                "sections": {},
                "error": str(e),
            }
    
    def generate(
        self,
        config: Optional[AgentConfig] = None,
        output_dir: str = "./output",
    ) -> AgentOutput:
        """Generate interview notebooks.
        
        This is a convenience method that returns a typed AgentOutput.
        
        Args:
            config: Optional AgentConfig override
            output_dir: Output directory for notebooks
            
        Returns:
            AgentOutput with generation results
        """
        from .graph.workflow import run_agent
        
        self._ensure_configured()
        
        agent_config = config or AgentConfig(**self._config_dict) if self._config_dict else AgentConfig()
        return run_agent(agent_config, output_dir=output_dir)
