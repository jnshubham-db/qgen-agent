"""Main CLI entry point for the Live Coding Agent using Click."""

import json
import logging
import os
import sys
import warnings
from pathlib import Path
from typing import Optional

import click
from rich.console import Console, Group
from rich.live import Live
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table
from rich.text import Text

# Suppress noisy logs from mlflow/alembic (loaded by dspy as a dependency)
logging.getLogger("mlflow").setLevel(logging.WARNING)
logging.getLogger("alembic").setLevel(logging.WARNING)

# Suppress Pydantic serialization warnings from DSPy internals
warnings.filterwarnings("ignore", message=".*Pydantic serializer warnings.*")
warnings.filterwarnings("ignore", message=".*PydanticSerializationUnexpectedValue.*")

from .config import settings, configure_dspy, get_workspace_client
from .graph import run_agent
from .logger import (
    LogLevel,
    log_databricks_connection,
    log_debug,
    log_error,
    log_info,
    setup_logger,
)
from .models import (
    AgentConfig,
    DatasetConfig,
    Difficulty,
    Domain,
    QuestionConfig,
    QuestionDifficulty,
)
console = Console()


def parse_difficulty(difficulty_str: str) -> Difficulty:
    """Parse difficulty string to enum."""
    mapping = {
        "easy": Difficulty.EASY,
        "medium": Difficulty.MEDIUM,
        "hard": Difficulty.HARD,
        # Legacy aliases
        "level1": Difficulty.EASY,
        "level2": Difficulty.MEDIUM,
        "level3": Difficulty.HARD,
    }
    return mapping.get(difficulty_str.lower(), Difficulty.MEDIUM)


def create_question_config(
    count: int,
    difficulties: Optional[list[str]] = None,
    default_points: Optional[list[int]] = None,
) -> QuestionConfig:
    """Create QuestionConfig from CLI parameters."""
    if difficulties is None:
        # Default: distribute across levels
        if count <= 2:
            difficulties = ["easy"] * count
        elif count <= 4:
            difficulties = ["easy", "easy", "medium", "medium"][:count]
        else:
            difficulties = ["easy", "easy", "medium", "medium", "hard"][:count]

    if default_points is None:
        # Assign points based on difficulty
        default_points = []
        for d in difficulties:
            if d in ["easy", "level1"]:
                default_points.append(10)
            elif d in ["medium", "level2"]:
                default_points.append(25)
            else:
                default_points.append(35)

    question_difficulties = []
    for i, d in enumerate(difficulties[:count]):
        points = default_points[i] if i < len(default_points) else 25
        question_difficulties.append(QuestionDifficulty(
            level=parse_difficulty(d),
            points=points,
        ))

    return QuestionConfig(difficulties=question_difficulties)


@click.group()
@click.version_option(version="0.1.0")
@click.option(
    "--debug",
    is_flag=True,
    help="Enable debug mode with detailed logging",
)
@click.pass_context
def cli(ctx, debug: bool):
    """Live Coding Notebook Generator Agent.

    Generate SQL, Python, and Spark interview notebooks with AI.
    """
    # Ensure context object exists
    ctx.ensure_object(dict)
    ctx.obj["debug"] = debug
    
    # Set up logging based on debug flag
    log_level = LogLevel.DEBUG if debug else LogLevel.INFO
    setup_logger(level=log_level, show_path=debug)


@cli.command()
@click.option(
    "--config", "-c",
    type=click.Path(exists=True, path_type=Path),
    help="Path to JSON configuration file",
)
@click.option(
    "--dataset-description", "-d",
    type=str,
    default="Generate an e-commerce dataset with customers, orders, and products",
    help="Free-form description of the dataset to generate (e.g., 'Generate dataset for a movie recommendation engine')",
)
@click.option(
    "--sql-count",
    type=int,
    default=3,
    help="Number of SQL questions",
)
@click.option(
    "--python-count",
    type=int,
    default=3,
    help="Number of Python questions",
)
@click.option(
    "--spark-count",
    type=int,
    default=1,
    help="Number of Spark optimization questions",
)
@click.option(
    "--output", "-o",
    type=click.Path(path_type=Path),
    default="./output",
    help="Output directory for notebooks",
)
@click.option(
    "--dataset-output-path",
    type=str,
    default=None,
    help="Output path for generated datasets (default: file:/Workspace/Shared/livecoding_datasets)",
)
@click.option(
    "--verbose", "-v",
    is_flag=True,
    help="Enable verbose output",
)
@click.pass_context
def generate(
    ctx,
    config: Optional[Path],
    dataset_description: str,
    sql_count: int,
    python_count: int,
    spark_count: int,
    output: Path,
    dataset_output_path: Optional[str],
    verbose: bool,
):
    """Generate interview notebooks.

    Creates SQL, Python, and Spark interview notebooks with questions,
    answers, and hints for interviewers.
    """
    debug = ctx.obj.get("debug", False)
    
    # If verbose is set but debug wasn't from parent, enable debug logging
    if verbose and not debug:
        setup_logger(level=LogLevel.DEBUG, show_path=True)
    
    console.print(Panel.fit(
        "[bold blue]Live Coding Notebook Generator Agent[/bold blue]\n"
        "Generating interview notebooks with AI",
        border_style="blue",
    ))
    
    log_info("Starting notebook generation...")

    # Load or create configuration
    if config:
        console.print(f"\n[dim]Loading configuration from:[/dim] {config}")
        with open(config) as f:
            config_data = json.load(f)
        agent_config = AgentConfig(**config_data)
    else:
        # Build dataset config with free-form description
        dataset_config = DatasetConfig(
            dataset_description=dataset_description,
        )
        if dataset_output_path:
            dataset_config.output_path = dataset_output_path

        agent_config = AgentConfig(
            dataset=dataset_config,
            sql_questions=create_question_config(sql_count),
            python_questions=create_question_config(python_count),
            spark_questions=create_question_config(spark_count, ["medium"] * spark_count, [100] * spark_count),
            output_dir_local=str(output),
        )

    # Determine output directories
    output_dir_local = agent_config.output_dir_local or str(output)
    output_dir_databricks = agent_config.output_dir_databricks or ""

    # Display configuration
    config_table = Table(title="Configuration", show_header=False, border_style="dim")
    config_table.add_column("Setting", style="cyan")
    config_table.add_column("Value", style="green")

    # Truncate long descriptions for display
    desc_display = agent_config.dataset.dataset_description[:50] + "..." if len(agent_config.dataset.dataset_description) > 50 else agent_config.dataset.dataset_description
    config_table.add_row("Dataset", desc_display)
    config_table.add_row("SQL Questions", str(len(agent_config.sql_questions.difficulties)))
    config_table.add_row("Python Questions", str(len(agent_config.python_questions.difficulties)))
    config_table.add_row("Spark Questions", str(len(agent_config.spark_questions.difficulties)))
    config_table.add_row("Output Directory (Local)", output_dir_local)
    if output_dir_databricks:
        config_table.add_row("Output Directory (Databricks)", output_dir_databricks)

    console.print(config_table)
    console.print()

    try:
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            task = progress.add_task("[cyan]Running agent workflow...", total=None)

            # Run the agent
            result = run_agent(
                agent_config,
                output_dir=output_dir_local,
                output_dir_databricks=output_dir_databricks,
            )

            progress.update(task, completed=True)

        # Display results
        console.print("\n[bold green]Generation Complete![/bold green]\n")

        results_table = Table(title="Results", border_style="green")
        results_table.add_column("Section", style="cyan")
        results_table.add_column("Questions", justify="center")
        results_table.add_column("Validation", justify="center")
        results_table.add_column("Retries", justify="center")
        results_table.add_column("Errors", style="dim", max_width=50)

        for section_name, section_output in [
            ("SQL", result.sql_output),
            ("Python", result.python_output),
            ("Spark", result.spark_output),
        ]:
            status = "[green]PASSED[/green]" if section_output.validation_passed else "[red]FAILED[/red]"
            # Format error messages (show first error if any)
            errors = ""
            if section_output.error_messages:
                errors = section_output.error_messages[0][:47] + "..." if len(section_output.error_messages[0]) > 50 else section_output.error_messages[0]
            results_table.add_row(
                section_name,
                str(len(section_output.questions)),
                status,
                str(section_output.retry_count),
                errors,
            )

        console.print(results_table)
        
        # Show detailed errors for failed sections
        failed_sections = []
        for section_name, section_output in [
            ("SQL", result.sql_output),
            ("Python", result.python_output),
            ("Spark", result.spark_output),
        ]:
            if not section_output.validation_passed and section_output.error_messages:
                failed_sections.append((section_name, section_output.error_messages))
        
        if failed_sections:
            console.print("\n[bold red]Validation Errors:[/bold red]")
            for section_name, errors in failed_sections:
                console.print(f"\n[bold]{section_name}:[/bold]")
                for error in errors:
                    if error:  # Skip empty strings
                        console.print(f"  [red]•[/red] {error}")

        # List generated files
        console.print("\n[bold]Generated Notebooks:[/bold]")
        for nb in result.notebooks:
            if nb.is_answer:
                console.print(f"  [dim]Solutions/[/dim]{nb.filename}")
            else:
                console.print(f"  {nb.filename}")

        # Summary
        if result.success:
            console.print("\n[bold green]SUCCESS:[/bold green] All sections validated successfully!")
        else:
            console.print("\n[bold yellow]WARNING:[/bold yellow] Some sections failed validation. Review the notebooks.")

        # Show log file location
        from .logger import get_log_file_path
        log_file = get_log_file_path()
        if log_file:
            console.print(f"\n[dim]Full logs: {log_file}[/dim]")

        return 0 if result.success else 1

    except Exception as e:
        console.print(f"\n[bold red]ERROR:[/bold red] {e}")
        if verbose:
            console.print_exception()
        
        # Show log file location even on error
        from .logger import get_log_file_path
        log_file = get_log_file_path()
        if log_file:
            console.print(f"\n[dim]Full logs: {log_file}[/dim]")
        
        return 1


@cli.command()
@click.argument("config_file", type=click.Path(path_type=Path))
def validate_config(config_file: Path):
    """Validate a configuration file.

    Checks that the configuration file is valid JSON and
    contains all required fields.
    """
    try:
        with open(config_file) as f:
            config_data = json.load(f)

        config = AgentConfig(**config_data)

        console.print("[bold green]Configuration is valid![/bold green]")

        # Display summary
        console.print(f"\nDataset: {config.dataset.input_type.value}")
        console.print(f"SQL Questions: {len(config.sql_questions.difficulties)}")
        console.print(f"Python Questions: {len(config.python_questions.difficulties)}")
        console.print(f"Spark Questions: {len(config.spark_questions.difficulties)}")

    except json.JSONDecodeError as e:
        console.print(f"[bold red]Invalid JSON:[/bold red] {e}")
        sys.exit(1)
    except Exception as e:
        console.print(f"[bold red]Configuration Error:[/bold red] {e}")
        sys.exit(1)


@cli.command()
@click.option(
    "--output", "-o",
    type=click.Path(path_type=Path),
    default="./sample_config.json",
    help="Output path for sample configuration",
)
def init(output: Path):
    """Create a sample configuration file.

    Generates a sample_config.json file with default settings
    that you can customize.
    """
    sample_config = {
        "dataset": {
            "domain": "ecommerce",
            "description": "E-commerce platform with orders and customers",
            "large_table_rows": 10000000,
            "small_table_rows": 10000,
        },
        "sql_questions": {
            "difficulties": [
                {"level": "easy", "points": 10},
                {"level": "easy", "points": 15},
                {"level": "medium", "points": 25},
                {"level": "medium", "points": 25},
                {"level": "hard", "points": 25},
            ]
        },
        "python_questions": {
            "difficulties": [
                {"level": "easy", "points": 25},
                {"level": "easy", "points": 25},
                {"level": "hard", "points": 50},
            ]
        },
        "spark_questions": {
            "difficulties": [
                {"level": "medium", "points": 100},
            ]
        },
        "use_dataset_for_python": False,
        "output_dir_local": "./output",
        "output_dir_databricks": "/Workspace/Shared/livecoding_agent/output",
    }

    with open(output, "w") as f:
        json.dump(sample_config, f, indent=2)

    console.print(f"[bold green]Created sample configuration:[/bold green] {output}")
    console.print("\nEdit this file and run:")
    console.print(f"  [cyan]livecoding generate --config {output}[/cyan]")


@cli.command()
@click.option(
    "--query", "-q",
    type=str,
    default="What is 2 + 2? Answer with just the number.",
    help="Test query to send to the LLM",
)
@click.pass_context
def test(ctx, query: str):
    """Test DSPy and Databricks connection.

    Verifies that:
    1. Databricks workspace is accessible
    2. LLM endpoint is configured correctly
    3. DSPy can generate a response

    Use this to debug connection issues before running generation.
    """
    import dspy
    from rich.markdown import Markdown
    
    debug = ctx.obj.get("debug", False)
    
    console.print(Panel.fit(
        "[bold blue]Live Coding Agent - Connection Test[/bold blue]",
        border_style="blue",
    ))
    
    # Step 1: Test Databricks workspace connection
    console.print("\n[bold]Step 1:[/bold] Testing Databricks workspace connection...")
    
    try:
        workspace = get_workspace_client()
        current_user = workspace.current_user.me()
        console.print(f"  ✅ Connected to Databricks workspace")
        console.print(f"  👤 User: {current_user.user_name}")
        console.print(f"  🔗 Host: {workspace.config.host}")
        log_databricks_connection(True, endpoint=workspace.config.host)
    except Exception as e:
        console.print(f"  ❌ Failed to connect to Databricks: {e}")
        log_databricks_connection(False, error=str(e))
        console.print("\n[bold red]Troubleshooting tips:[/bold red]")
        console.print("  1. Check DATABRICKS_CONFIG_PROFILE environment variable")
        console.print("  2. Verify ~/.databrickscfg has correct credentials")
        console.print("  3. Or set DATABRICKS_HOST and DATABRICKS_TOKEN directly")
        sys.exit(1)
    
    # Step 2: Configure DSPy
    console.print("\n[bold]Step 2:[/bold] Configuring DSPy with Databricks LLM endpoint...")
    
    try:
        lm = configure_dspy()
        console.print(f"  ✅ DSPy configured successfully")
        console.print(f"  🤖 Model: {settings.databricks_llm_endpoint}")
        log_debug(f"DSPy LM configured: {lm}")
    except Exception as e:
        console.print(f"  ❌ Failed to configure DSPy: {e}")
        log_error(f"DSPy configuration failed: {e}")
        console.print("\n[bold red]Troubleshooting tips:[/bold red]")
        console.print("  1. Verify DATABRICKS_LLM_ENDPOINT is set correctly")
        console.print("  2. Ensure the model serving endpoint exists and is running")
        console.print("  3. Check you have access permissions to the endpoint")
        sys.exit(1)
    
    # Step 3: Test a simple query
    console.print(f"\n[bold]Step 3:[/bold] Testing LLM with query: \"{query}\"")
    
    try:
        # Create a simple signature for testing
        class SimpleQA(dspy.Signature):
            """Answer the question concisely."""
            question: str = dspy.InputField()
            answer: str = dspy.OutputField()
        
        # Use ChainOfThought for a more robust test
        predictor = dspy.ChainOfThought(SimpleQA)
        
        log_debug(f"Sending test query: {query}")
        
        with console.status("[bold green]Waiting for LLM response...[/bold green]"):
            result = predictor(question=query)
        
        console.print(f"  ✅ LLM responded successfully!")
        console.print(f"\n[bold]Response:[/bold]")
        console.print(Panel(result.answer, border_style="green"))
        
        log_debug(f"LLM response: {result.answer}")
        
        # Show reasoning in debug mode
        if debug and hasattr(result, 'reasoning') and result.reasoning:
            console.print(f"\n[bold dim]Reasoning (debug mode):[/bold dim]")
            console.print(Panel(result.reasoning, border_style="dim"))
        
    except Exception as e:
        console.print(f"  ❌ LLM query failed: {e}")
        log_error(f"LLM query failed: {e}")
        if debug:
            console.print_exception()
        console.print("\n[bold red]Troubleshooting tips:[/bold red]")
        console.print("  1. Check the model endpoint is running (not scaled to zero)")
        console.print("  2. Verify the endpoint supports the required API")
        console.print("  3. Check for rate limiting or quota issues")
        sys.exit(1)
    
    # Step 4: Check settings (optional)
    console.print("\n[bold]Step 4:[/bold] Current configuration summary")
    
    settings_table = Table(show_header=False, border_style="dim")
    settings_table.add_column("Setting", style="cyan")
    settings_table.add_column("Value", style="green")
    
    settings_table.add_row("LLM Endpoint", settings.databricks_llm_endpoint)
    settings_table.add_row("Cluster ID", settings.databricks_cluster_id or "[dim]Not set[/dim]")
    settings_table.add_row("Max Retries", str(settings.max_retries))
    settings_table.add_row("Output Dir", str(settings.output_dir))
    
    console.print(settings_table)
    
    console.print("\n[bold green]✅ All tests passed! The agent is ready to use.[/bold green]")
    console.print("\nRun [cyan]livecoding generate[/cyan] to create interview notebooks.")


@cli.command()
@click.pass_context
def info(ctx):
    """Display current configuration and environment info.

    Shows all configured settings and environment variables.
    """
    console.print(Panel.fit(
        "[bold blue]Live Coding Agent - Configuration Info[/bold blue]",
        border_style="blue",
    ))
    
    # Environment info
    console.print("\n[bold]Environment:[/bold]")
    env_vars = [
        "DATABRICKS_CONFIG_PROFILE",
        "DATABRICKS_HOST",
        "DATABRICKS_LLM_ENDPOINT",
        "DATABRICKS_CLUSTER_ID",
    ]
    
    env_table = Table(show_header=True, border_style="dim")
    env_table.add_column("Variable", style="cyan")
    env_table.add_column("Value", style="green")
    
    for var in env_vars:
        value = os.environ.get(var, "[dim]Not set[/dim]")
        # Mask tokens
        if "TOKEN" in var and value and value != "[dim]Not set[/dim]":
            value = value[:10] + "..." if len(value) > 10 else "***"
        env_table.add_row(var, value)
    
    console.print(env_table)
    
    # Settings
    console.print("\n[bold]Resolved Settings:[/bold]")
    
    settings_table = Table(show_header=True, border_style="dim")
    settings_table.add_column("Setting", style="cyan")
    settings_table.add_column("Value", style="green")
    
    settings_table.add_row("LLM Endpoint", settings.databricks_llm_endpoint)
    settings_table.add_row("Cluster ID", settings.databricks_cluster_id or "[dim]Not set[/dim]")
    settings_table.add_row("Max Retries", str(settings.max_retries))
    settings_table.add_row("Output Dir", str(settings.output_dir))
    
    console.print(settings_table)


# =============================================================================
# Deployment Progress Tracker for Live Table Display
# =============================================================================

class DeploymentStatus:
    """Status constants for deployment resources."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    SUCCESS = "success"
    FAILED = "failed"
    SKIPPED = "skipped"
    EXISTS = "exists"


class DeploymentResource:
    """Represents a resource being deployed with its status."""
    
    STATUS_STYLES = {
        DeploymentStatus.PENDING: ("○", "dim"),
        DeploymentStatus.IN_PROGRESS: ("◐", "yellow"),
        DeploymentStatus.SUCCESS: ("✓", "green"),
        DeploymentStatus.FAILED: ("✗", "red"),
        DeploymentStatus.SKIPPED: ("⊘", "dim"),
        DeploymentStatus.EXISTS: ("✓", "cyan"),
    }
    
    def __init__(self, resource_id: str, resource_type: str, name: str, details: str = ""):
        self.resource_id = resource_id
        self.resource_type = resource_type
        self.name = name
        self.details = details
        self.status = DeploymentStatus.PENDING
        self.message = ""
    
    def get_status_display(self) -> Text:
        """Get styled status text for display."""
        icon, color = self.STATUS_STYLES.get(self.status, ("?", "white"))
        status_text = Text()
        status_text.append(f"{icon} ", style=color)
        
        status_name = self.status.replace("_", " ").title()
        if self.message:
            status_text.append(f"{status_name}: {self.message}", style=color)
        else:
            status_text.append(status_name, style=color)
        
        return status_text


class DeploymentProgressTracker:
    """Manages a live-updating deployment progress display.
    
    Shows a table with all resources and their deployment status,
    with a status header showing the current action.
    """
    
    def __init__(self, console: Console):
        self.console = console
        self.resources: dict[str, DeploymentResource] = {}
        self.resource_order: list[str] = []
        self.current_action = "Initializing..."
        self.live: Optional[Live] = None
    
    def add_resource(
        self,
        resource_id: str,
        resource_type: str,
        name: str,
        details: str = "",
    ) -> None:
        """Add a resource to track."""
        resource = DeploymentResource(resource_id, resource_type, name, details)
        self.resources[resource_id] = resource
        self.resource_order.append(resource_id)
    
    def _refresh_display(self) -> None:
        """Refresh the live display with current state."""
        if self.live:
            self.live.update(self._build_display())
    
    def update_status(
        self,
        resource_id: str,
        status: str,
        message: str = "",
    ) -> None:
        """Update the status of a resource."""
        if resource_id in self.resources:
            self.resources[resource_id].status = status
            self.resources[resource_id].message = message
            self._refresh_display()
    
    def set_action(self, action: str) -> None:
        """Set the current action being performed."""
        self.current_action = action
        self._refresh_display()
    
    def _build_table(self) -> Table:
        """Build the deployment status table."""
        table = Table(
            show_header=True,
            border_style="dim",
            title=None,
            title_justify="left",
            expand=False,
        )
        table.add_column("Type", style="cyan", width=12)
        table.add_column("Name", style="green", width=30)
        table.add_column("Path/Details", style="dim", width=50, overflow="fold")
        table.add_column("Status", width=25)
        
        for resource_id in self.resource_order:
            resource = self.resources[resource_id]
            table.add_row(
                resource.resource_type,
                resource.name,
                resource.details,
                resource.get_status_display(),
            )
        
        return table
    
    def _build_display(self) -> Group:
        """Build the complete display with status header and table."""
        # Status header with spinner-like animation
        status_line = Text()
        status_line.append("⟳ ", style="cyan bold")
        status_line.append(self.current_action, style="cyan")
        
        return Group(
            status_line,
            Text(""),  # Empty line for spacing
            self._build_table(),
        )
    
    def __enter__(self) -> "DeploymentProgressTracker":
        """Start the live display."""
        self.live = Live(
            self._build_display(),
            console=self.console,
            refresh_per_second=10,
            transient=True,  # Replace in place for live updates
        )
        self.live.__enter__()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Stop the live display."""
        if self.live:
            # Final update to show completed state before exiting
            self.live.update(self._build_display())
            self.live.__exit__(exc_type, exc_val, exc_tb)
            
            # Print the final state permanently after live display ends
            self.console.print(self._build_display())
        return False


@cli.command()
@click.option(
    "--config", "-c",
    type=click.Path(exists=True, path_type=Path),
    help="Path to existing tool_config.json to use (skips interactive prompts for paths)",
)
@click.option(
    "--save-config/--no-save-config",
    default=True,
    help="Save tool_config.json locally after setup",
)
@click.pass_context
def configure(
    ctx,
    config: Optional[Path],
    save_config: bool,
):
    """Interactive setup wizard for Databricks workspace.

    Guides you through:
    1. Databricks profile selection
    2. Unity Catalog setup (catalog/schema/volume)
    3. Workspace path configuration
    4. Validation jobs deployment
    5. (Optional) Databricks App deployment

    Run this once before using the agent for the first time.
    
    Path Structure Created:
    - Volume: /Volumes/{catalog}/{schema}/{volume}/
      - datasets/  -> Dataset CSV files
      - history/   -> Execution history JSON files
      - whls/      -> Whl files for app deployment (if deploying app)
    - Workspace: {workspace_base_path}/
      - code/       -> Generated notebooks
      - validation/ -> Validation notebooks
    
    Usage:
        livecoding configure                    # Interactive mode
        livecoding configure --config my_config.json  # Use existing config
    
    After installing the whl files, run this command to set up all required
    Databricks resources. The tool_config.json file is optional - the agent
    works with built-in defaults if no config file exists.
    """
    from .tool_config import (
        configure_workspace_with_options,
        _get_default_tools,
        ToolsConfiguration,
        DEFAULT_CATALOG,
        DEFAULT_SCHEMA,
        DEFAULT_VOLUME,
        DEFAULT_WORKSPACE_BASE_PATH,
    )
    
    console.print(Panel.fit(
        "[bold blue]Live Coding Agent - Interactive Setup Wizard[/bold blue]",
        border_style="blue",
    ))
    
    # =========================================================================
    # Load config from file if provided
    # =========================================================================
    loaded_config: Optional[ToolsConfiguration] = None
    if config:
        console.print(f"\n[dim]Loading configuration from: {config}[/dim]")
        try:
            with open(config) as f:
                config_data = json.load(f)
            loaded_config = ToolsConfiguration(**config_data)
            console.print(f"  ✅ Loaded configuration from: [green]{config}[/green]")
        except Exception as e:
            console.print(f"  ❌ Failed to load config: {e}")
            sys.exit(1)
    
    # =========================================================================
    # Step 1: Databricks Profile
    # =========================================================================
    console.print("\n[bold cyan]Step 1: Databricks Connection[/bold cyan]")
    
    profile = click.prompt(
        "  Databricks profile name",
        default="DEFAULT",
        show_default=True,
    )
    
    # Set profile and test connection
    os.environ["DATABRICKS_CONFIG_PROFILE"] = profile
    
    try:
        workspace = get_workspace_client()
        current_user = workspace.current_user.me()
        console.print(f"  ✅ Connected as: [green]{current_user.user_name}[/green]")
        console.print(f"  🔗 Host: [dim]{workspace.config.host}[/dim]")
    except Exception as e:
        console.print(f"  ❌ Connection failed: {e}")
        console.print("\n[bold red]Please check your Databricks credentials.[/bold red]")
        sys.exit(1)
    
    # =========================================================================
    # If config was provided, extract paths from it
    # =========================================================================
    if loaded_config:
        # Parse catalog/schema/volume from volume_base_path
        # Format: /Volumes/{catalog}/{schema}/{volume}
        volume_parts = loaded_config.volume_base_path.strip("/").split("/")
        if len(volume_parts) >= 4 and volume_parts[0] == "Volumes":
            catalog = volume_parts[1]
            schema = volume_parts[2]
            volume = volume_parts[3]
        else:
            # Fall back to defaults if parsing fails
            catalog = DEFAULT_CATALOG
            schema = DEFAULT_SCHEMA
            volume = DEFAULT_VOLUME
        
        workspace_base_path = loaded_config.workspace_base_path
        volume_base_path = loaded_config.volume_base_path
        
        console.print("\n[bold cyan]Using paths from config file:[/bold cyan]")
        console.print(f"  📂 Volume: [green]{volume_base_path}[/green]")
        console.print(f"     ├── datasets/  [dim]Dataset CSV files[/dim]")
        console.print(f"     └── history/   [dim]Execution history JSON files[/dim]")
        console.print(f"  📂 Workspace: [green]{workspace_base_path}[/green]")
        console.print(f"     ├── code/       [dim]Generated notebooks[/dim]")
        console.print(f"     └── validation/ [dim]Validation notebooks[/dim]")
    else:
        # =========================================================================
        # Step 2: Unity Catalog Configuration (Volume Path) - Interactive
        # =========================================================================
        console.print("\n[bold cyan]Step 2: Unity Catalog Configuration (Volume Path)[/bold cyan]")
        console.print("  [dim]This volume will store datasets and execution history[/dim]")
        
        # Catalog
        use_existing_catalog = click.confirm(
            "  Use existing catalog?",
            default=False,
        )
        
        if use_existing_catalog:
            catalog = click.prompt("  Catalog name", default=DEFAULT_CATALOG)
            use_existing_schema = click.confirm(
                "  Use existing schema?",
                default=False,
            )
            if use_existing_schema:
                schema = click.prompt("  Schema name", default=DEFAULT_SCHEMA)
                use_existing_volume = click.confirm(
                    "  Use existing volume?",
                    default=False,
                )
                if use_existing_volume:
                    volume = click.prompt("  Volume name", default=DEFAULT_VOLUME)
                else:
                    volume = DEFAULT_VOLUME
                    console.print(f"  📦 Will create volume: [cyan]{volume}[/cyan]")
            else:
                schema = DEFAULT_SCHEMA
                volume = DEFAULT_VOLUME
                console.print(f"  📦 Will create schema: [cyan]{schema}[/cyan]")
                console.print(f"  📦 Will create volume: [cyan]{volume}[/cyan]")
        else:
            catalog = DEFAULT_CATALOG
            schema = DEFAULT_SCHEMA
            volume = DEFAULT_VOLUME
            console.print(f"  📦 Will create catalog: [cyan]{catalog}[/cyan]")
            console.print(f"  📦 Will create schema: [cyan]{schema}[/cyan]")
            console.print(f"  📦 Will create volume: [cyan]{volume}[/cyan]")
        
        # Display the volume base path
        volume_base_path = f"/Volumes/{catalog}/{schema}/{volume}"
        console.print(f"\n  📂 Volume base path: [green]{volume_base_path}[/green]")
        console.print(f"     ├── datasets/  [dim]Dataset CSV files[/dim]")
        console.print(f"     └── history/   [dim]Execution history JSON files[/dim]")
        
        # =========================================================================
        # Step 3: Workspace Path Configuration
        # =========================================================================
        console.print("\n[bold cyan]Step 3: Workspace Path Configuration[/bold cyan]")
        console.print("  [dim]This path will contain generated notebooks and validation[/dim]")
        
        workspace_base_path = click.prompt(
            "  Workspace base path",
            default=DEFAULT_WORKSPACE_BASE_PATH,
            show_default=True,
        )
        
        console.print(f"\n  📂 Workspace base path: [green]{workspace_base_path}[/green]")
        console.print(f"     ├── code/       [dim]Generated notebooks[/dim]")
        console.print(f"     └── validation/ [dim]Validation notebooks[/dim]")
    
    # =========================================================================
    # Step 4 (or 2 if config provided): Deploy Workspace Objects
    # =========================================================================
    step_num = "2" if loaded_config else "4"
    console.print(f"\n[bold cyan]Step {step_num}: Deploy Workspace Objects[/bold cyan]")
    
    # Get tools for display (from loaded config or defaults)
    validation_path = f"{workspace_base_path.rstrip('/')}/validation"
    if loaded_config and loaded_config.tools:
        display_tools = loaded_config.tools
    else:
        display_tools = _get_default_tools(validation_path)
    
    # Display what will be deployed (preview table)
    console.print("\n  [bold]Objects to deploy:[/bold]")
    
    preview_table = Table(show_header=True, border_style="dim", show_lines=False)
    preview_table.add_column("Type", style="cyan")
    preview_table.add_column("Name", style="green")
    preview_table.add_column("Path/Details", style="dim")
    
    # Unity Catalog objects
    preview_table.add_row("Catalog", catalog, "Unity Catalog")
    preview_table.add_row("Schema", schema, f"{catalog}.{schema}")
    preview_table.add_row("Volume", volume, f"{catalog}.{schema}.{volume}")
    preview_table.add_row("", "datasets/", f"{volume_base_path}/datasets")
    preview_table.add_row("", "history/", f"{volume_base_path}/history")
    
    # Workspace folders
    preview_table.add_row("Folder", "code/", f"{workspace_base_path}/code")
    preview_table.add_row("Folder", "validation/", validation_path)
    
    # Validation jobs
    for tool in display_tools:
        preview_table.add_row("Notebook", tool.notebook_name, validation_path)
        preview_table.add_row("Job", tool.job_name, tool.job_task_key)
    
    console.print(preview_table)
    
    if save_config:
        console.print(f"\n  [dim]Config will be saved to: ./tool_config.json[/dim]")
    
    deploy_workspace = click.confirm(
        "\n  Deploy these workspace objects?",
        default=True,
    )
    
    if not deploy_workspace:
        console.print("\n[yellow]Setup cancelled by user.[/yellow]")
        sys.exit(0)
    
    # Deploy workspace objects with live-updating table
    console.print("\n  [bold]Deploying...[/bold]\n")
    
    try:
        # Suppress logging during live display to prevent output conflicts
        import logging
        livecoding_logger = logging.getLogger("livecoding")
        original_level = livecoding_logger.level
        # Only suppress console output, file logging continues
        for handler in livecoding_logger.handlers:
            if hasattr(handler, 'console'):  # RichHandler
                handler.setLevel(logging.CRITICAL)
        
        # Create the progress tracker with all resources
        tracker = DeploymentProgressTracker(console)
        
        # Add Unity Catalog resources
        tracker.add_resource("catalog", "Catalog", catalog, "Unity Catalog")
        tracker.add_resource("schema", "Schema", schema, f"{catalog}.{schema}")
        tracker.add_resource("volume", "Volume", volume, f"{catalog}.{schema}.{volume}")
        
        # Add workspace folders
        tracker.add_resource("folder_code", "Folder", "code/", f"{workspace_base_path}/code")
        tracker.add_resource("folder_validation", "Folder", "validation/", validation_path)
        
        # Add notebooks and jobs for each tool
        for tool in display_tools:
            notebook_id = f"notebook_{tool.tool_name}"
            job_id = f"job_{tool.tool_name}"
            tracker.add_resource(notebook_id, "Notebook", tool.notebook_name, validation_path)
            tracker.add_resource(job_id, "Job", tool.job_name, tool.job_task_key)
        
        # Run deployment with live progress tracking
        with tracker:
            job_ids, config = configure_workspace_with_options(
                catalog=catalog,
                schema=schema,
                volume=volume,
                workspace_base_path=workspace_base_path,
                save_config=save_config,
                progress_callback=tracker.update_status,
                action_callback=tracker.set_action,
            )
        
        # Restore logging level
        for handler in livecoding_logger.handlers:
            if hasattr(handler, 'console'):
                handler.setLevel(original_level)
        
        console.print("\n  [bold green]✅ Workspace objects deployed successfully![/bold green]")
        
        # Show created jobs summary
        jobs_table = Table(title="Created Jobs", border_style="green")
        jobs_table.add_column("Tool", style="cyan")
        jobs_table.add_column("Job ID", style="green")
        
        for tool_name, job_id in job_ids.items():
            jobs_table.add_row(tool_name, str(job_id))
        
        console.print(jobs_table)
        
    except Exception as e:
        # Restore logging level on error
        try:
            for handler in livecoding_logger.handlers:
                if hasattr(handler, 'console'):
                    handler.setLevel(original_level)
        except Exception:
            pass
        
        console.print(f"\n  [bold red]❌ Deployment failed: {e}[/bold red]")
        if ctx.obj.get("debug", False):
            console.print_exception()
        sys.exit(1)
    
    # =========================================================================
    # Step: Deploy Databricks App (Interactive)
    # =========================================================================
    app_result = None
    step_num_app = "3" if loaded_config else "5"
    
    console.print(f"\n[bold cyan]Step {step_num_app}: Databricks App Deployment (Optional)[/bold cyan]")
    console.print("  [dim]Deploy the agent as a Databricks App with a web UI[/dim]")
    
    deploy_app = click.confirm(
        "\n  Deploy as a Databricks App?",
        default=True,
    )
    
    if deploy_app:
        from .deploy import deploy_databricks_app, find_local_whl_files, DeploymentResult
        
        # Look for local whl files
        console.print("\n  [dim]Searching for whl files...[/dim]")
        whl_paths = find_local_whl_files()
        
        if whl_paths:
            console.print(f"  ✅ Found {len(whl_paths)} whl files:")
            for p in whl_paths:
                console.print(f"     • [green]{p.name}[/green]")
        else:
            console.print("  [yellow]⚠️  No whl files found in current directory or ./dist/[/yellow]")
            console.print("  [dim]Please provide the path to the folder containing whl files.[/dim]")
            console.print("  [dim]Or press Enter to skip app deployment.[/dim]")
            
            whl_dir_str = click.prompt(
                "  Path to whl files directory (or Enter to skip)",
                default="",
                show_default=False,
            )
            
            if not whl_dir_str:
                console.print("  [yellow]Skipping app deployment.[/yellow]")
                console.print("  [dim]You can deploy later with 'livecoding app deploy'[/dim]")
                deploy_app = False
            else:
                whl_dir = Path(whl_dir_str)
                if not whl_dir.exists():
                    console.print(f"  [red]❌ Directory does not exist: {whl_dir}[/red]")
                    console.print("  [dim]Skipping app deployment. You can deploy later with 'livecoding app deploy'[/dim]")
                    deploy_app = False
                else:
                    # Search in the provided directory
                    whl_paths = list(whl_dir.glob("*.whl"))
                    
                    if not whl_paths:
                        console.print(f"  [red]❌ No whl files found in {whl_dir}[/red]")
                        console.print("  [dim]Skipping app deployment. You can deploy later with 'livecoding app deploy'[/dim]")
                        deploy_app = False
        
        if deploy_app and whl_paths:
            from .deploy import DEFAULT_SERVING_ENDPOINT
            
            # Get app name
            app_name = click.prompt(
                "\n  App name",
                default="livecoding-agent",
                show_default=True,
            )
            
            # Get LLM endpoint for the app to connect to
            serving_endpoint = click.prompt(
                "  LLM serving endpoint",
                default=DEFAULT_SERVING_ENDPOINT,
                show_default=True,
            )
            
            # Ask if user wants to start the app after deployment
            start_app_after = click.confirm(
                "  Start the app after deployment?",
                default=True,
            )
            
            # Show what will be deployed
            app_folder_path = f"{workspace_base_path}/app"
            console.print("\n  [bold]App deployment configuration:[/bold]")
            app_deploy_table = Table(show_header=False, border_style="dim")
            app_deploy_table.add_column("Setting", style="cyan")
            app_deploy_table.add_column("Value", style="green")
            app_deploy_table.add_row("App Name", app_name)
            app_deploy_table.add_row("App Folder", app_folder_path)
            app_deploy_table.add_row("Whl Files", str(len(whl_paths)))
            app_deploy_table.add_row("LLM Endpoint", serving_endpoint)
            app_deploy_table.add_row("Start After Deploy", "Yes" if start_app_after else "No")
            app_deploy_table.add_row("", "")
            app_deploy_table.add_row("[dim]Permissions will be assigned to app service principal:[/dim]", "")
            app_deploy_table.add_row("  • Workspace folder", f"CAN_MANAGE on {workspace_base_path}")
            app_deploy_table.add_row("  • Catalog", f"ALL PRIVILEGES on {catalog}")
            app_deploy_table.add_row("  • Jobs", f"CAN_MANAGE on {len(job_ids)} validation jobs")
            console.print(app_deploy_table)
            
            proceed_deploy = click.confirm(
                "\n  Proceed with app deployment?",
                default=True,
            )
            
            if proceed_deploy:
                try:
                    console.print("\n  [bold]Deploying Databricks App...[/bold]\n")
                    
                    # Suppress logging during live display
                    import logging
                    livecoding_logger = logging.getLogger("livecoding")
                    original_level = livecoding_logger.level
                    for handler in livecoding_logger.handlers:
                        if hasattr(handler, 'console'):
                            handler.setLevel(logging.CRITICAL)
                    
                    # Create app deployment tracker
                    app_tracker = DeploymentProgressTracker(console)
                    
                    # Add app deployment resources
                    app_tracker.add_resource("app_folder", "Folder", "app/", app_folder_path)
                    app_tracker.add_resource("app_whls", "Whl Files", f"{len(whl_paths)} files", "Upload to workspace")
                    app_tracker.add_resource("app_config", "Config", "app.yml + requirements.txt", "Deployment files")
                    app_tracker.add_resource("app_create", "App", app_name, "Databricks App")
                    app_tracker.add_resource("app_deploy", "Deploy", "Source deployment", app_folder_path)
                    if start_app_after:
                        app_tracker.add_resource("app_start", "Start", "App startup", "May take a few minutes")
                    app_tracker.add_resource("app_permissions", "Permissions", "Service Principal", "Workspace + Catalog + Jobs")
                    
                    # Get job IDs as list
                    job_id_list = list(job_ids.values())
                    
                    # Run app deployment with live progress tracking
                    with app_tracker:
                        app_result = deploy_databricks_app(
                            workspace_client=workspace,
                            app_name=app_name,
                            workspace_path=workspace_base_path,
                            whl_paths=whl_paths,
                            serving_endpoint=serving_endpoint,
                            start_after_deploy=start_app_after,
                            catalog_name=catalog,
                            job_ids=job_id_list,
                            progress_callback=app_tracker.update_status,
                            action_callback=app_tracker.set_action,
                        )
                    
                    # Restore logging level
                    for handler in livecoding_logger.handlers:
                        if hasattr(handler, 'console'):
                            handler.setLevel(original_level)
                    
                    if app_result.status == "success":
                        console.print(f"\n  [bold green]✅ App deployed successfully![/bold green]")
                        console.print(f"     App name: [cyan]{app_result.app_name}[/cyan]")
                        if app_result.service_principal_id:
                            console.print(f"     Service Principal: [dim]{app_result.service_principal_id}[/dim]")
                        if app_result.app_url:
                            console.print(f"     App URL:  [green]{app_result.app_url}[/green]")
                        if app_result.deployment_id:
                            console.print(f"     Deployment ID: [dim]{app_result.deployment_id}[/dim]")
                    else:
                        console.print(f"\n  [bold red]❌ App deployment failed: {app_result.message}[/bold red]")
                
                except Exception as e:
                    # Restore logging level on error
                    try:
                        for handler in livecoding_logger.handlers:
                            if hasattr(handler, 'console'):
                                handler.setLevel(original_level)
                    except Exception:
                        pass
                    
                    console.print(f"\n  [bold red]❌ App deployment failed: {e}[/bold red]")
                    if ctx.obj.get("debug", False):
                        console.print_exception()
            else:
                console.print("  [yellow]App deployment skipped.[/yellow]")
    
    # =========================================================================
    # Summary
    # =========================================================================
    console.print("\n" + "=" * 60)
    
    summary_lines = [
        "[bold green]Setup Complete![/bold green]",
        "",
        f"Volume base path: [cyan]{config.volume_base_path}[/cyan]",
        f"  • Datasets: {config.dataset_output_path}",
        f"  • History:  {config.history_path}",
        "",
        f"Workspace base path: [cyan]{config.workspace_base_path}[/cyan]",
        f"  • Code:       {config.output_path}",
        f"  • Validation: {config.validation_path}",
        "",
        f"Validation jobs: [cyan]{len(job_ids)} created[/cyan]",
    ]
    
    if save_config:
        summary_lines.append("")
        summary_lines.append("Config saved to: [cyan]./tool_config.json[/cyan]")
    
    if app_result and app_result.status == "success":
        summary_lines.append("")
        summary_lines.append(f"Databricks App: [cyan]{app_result.app_name}[/cyan]")
        if app_result.app_path:
            summary_lines.append(f"  • Path: {app_result.app_path}")
        if app_result.service_principal_id:
            summary_lines.append(f"  • Service Principal: {app_result.service_principal_id}")
        if app_result.app_url:
            summary_lines.append(f"  • URL: [green]{app_result.app_url}[/green]")
    
    console.print(Panel.fit(
        "\n".join(summary_lines),
        border_style="green",
    ))
    
    console.print("\n[bold]Next steps:[/bold]")
    if app_result and app_result.status == "success" and app_result.app_url:
        console.print(f"  1. Open your app at [green]{app_result.app_url}[/green]")
        console.print("  2. Or run [cyan]livecoding test[/cyan] to verify the Databricks connection")
    else:
        console.print("  1. Run [cyan]livecoding test[/cyan] to verify the Databricks connection")
        console.print("  2. Run [cyan]livecoding generate --config sample_config.json[/cyan] to create notebooks")
        console.print("  3. Or run [cyan]livecoding serve --port 8000[/cyan] to start the API server")
        if not deploy_app:
            console.print("  4. Or run [cyan]livecoding app deploy[/cyan] to deploy as Databricks App later")


# =============================================================================
# Databricks App Management Commands
# =============================================================================

@cli.group()
def app():
    """Manage Databricks App deployment.
    
    Commands for deploying, starting, stopping, and managing the
    LiveCoding Agent as a Databricks App.
    
    The app is deployed to {workspace_path}/app/ folder, alongside:
    - {workspace_path}/code/       <- Generated notebooks
    - {workspace_path}/validation/ <- Validation notebooks
    
    Examples:
        livecoding app deploy --workspace-path /Workspace/app/QgenAgent
        livecoding app status --app-name livecoding-agent
        livecoding app stop --app-name livecoding-agent
    """
    pass


@app.command("deploy")
@click.option(
    "--app-name",
    type=str,
    default="livecoding-agent",
    help="Name for the Databricks App",
)
@click.option(
    "--workspace-path",
    type=str,
    required=True,
    help="Workspace base path (e.g., /Workspace/app/QgenAgent). App files go to {path}/app/",
)
@click.option(
    "--whl-dir",
    type=click.Path(exists=True, path_type=Path),
    help="Directory containing whl files (defaults to current directory and ./dist)",
)
@click.option(
    "--no-start",
    is_flag=True,
    help="Don't start the app after deployment",
)
@click.pass_context
def app_deploy(
    ctx,
    app_name: str,
    workspace_path: str,
    whl_dir: Optional[Path],
    no_start: bool,
):
    """Deploy the LiveCoding Agent as a Databricks App.
    
    Finds local whl files, uploads them to {workspace_path}/app/,
    and creates/deploys the app.
    
    Prerequisites:
        Download both whl files from the release:
        - livecoding_agent-*.whl
        - livecoding_agent_app-*.whl
    
    Examples:
        # Deploy with whls in current directory or ./dist
        livecoding app deploy --workspace-path /Workspace/app/QgenAgent
        
        # Deploy from specific directory
        livecoding app deploy --workspace-path /Workspace/app/QgenAgent --whl-dir ./downloads
    """
    from .deploy import deploy_databricks_app, find_local_whl_files
    from .config import settings
    
    console.print(Panel.fit(
        "[bold blue]Databricks App Deployment[/bold blue]",
        border_style="blue",
    ))
    
    # Test connection
    try:
        workspace = get_workspace_client()
        current_user = workspace.current_user.me()
        console.print(f"  ✅ Connected as: [green]{current_user.user_name}[/green]")
    except Exception as e:
        console.print(f"  ❌ Connection failed: {e}")
        sys.exit(1)
    
    # Find whl files
    search_paths = [whl_dir] if whl_dir else None
    whl_paths = find_local_whl_files(search_paths)
    
    if not whl_paths:
        console.print("\n[bold red]❌ No whl files found![/bold red]")
        console.print("  Please ensure you have downloaded both whl files:")
        console.print("    • livecoding_agent-*.whl")
        console.print("    • livecoding_agent_app-*.whl")
        console.print("\n  Place them in the current directory, ./dist, or use --whl-dir")
        sys.exit(1)
    
    console.print(f"\n  Found {len(whl_paths)} whl files:")
    for p in whl_paths:
        console.print(f"    • [green]{p.name}[/green]")
    
    console.print(f"\n  Deploying to: [cyan]{workspace_path}/app/[/cyan]")
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        task = progress.add_task("[cyan]Deploying app...", total=None)
        
        result = deploy_databricks_app(
            workspace_client=workspace,
            app_name=app_name,
            workspace_path=workspace_path,
            whl_paths=whl_paths,
            serving_endpoint=settings.databricks_llm_endpoint,
            start_after_deploy=not no_start,
        )
        
        progress.update(task, completed=True)
    
    if result.status == "success":
        console.print(f"\n[bold green]✅ Deployment successful![/bold green]")
        console.print(f"   App: [cyan]{result.app_name}[/cyan]")
        if result.app_path:
            console.print(f"   Path: [dim]{result.app_path}[/dim]")
        if result.app_url:
            console.print(f"   URL: [green]{result.app_url}[/green]")
    else:
        console.print(f"\n[bold red]❌ Deployment failed: {result.message}[/bold red]")
        sys.exit(1)


@app.command("status")
@click.option(
    "--app-name",
    type=str,
    default="livecoding-agent",
    help="Name of the Databricks App",
)
@click.pass_context
def app_status(ctx, app_name: str):
    """Get the status of a deployed Databricks App."""
    from .deploy import get_app_status
    
    workspace = get_workspace_client()
    status = get_app_status(workspace, app_name)
    
    status_table = Table(title=f"App: {app_name}", border_style="blue")
    status_table.add_column("Property", style="cyan")
    status_table.add_column("Value", style="green")
    
    for key, value in status.items():
        status_table.add_row(key, str(value) if value else "-")
    
    console.print(status_table)


@app.command("start")
@click.option(
    "--app-name",
    type=str,
    default="livecoding-agent",
    help="Name of the Databricks App",
)
@click.pass_context
def app_start(ctx, app_name: str):
    """Start a stopped Databricks App."""
    from .deploy import start_app
    
    console.print(f"Starting app: [cyan]{app_name}[/cyan]")
    
    workspace = get_workspace_client()
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        task = progress.add_task("[cyan]Starting app...", total=None)
        result = start_app(workspace, app_name)
        progress.update(task, completed=True)
    
    console.print(f"[bold green]✅ App started![/bold green]")
    if result.url:
        console.print(f"   URL: [green]{result.url}[/green]")


@app.command("stop")
@click.option(
    "--app-name",
    type=str,
    default="livecoding-agent",
    help="Name of the Databricks App",
)
@click.pass_context
def app_stop(ctx, app_name: str):
    """Stop a running Databricks App."""
    from .deploy import stop_app
    
    console.print(f"Stopping app: [cyan]{app_name}[/cyan]")
    
    workspace = get_workspace_client()
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        task = progress.add_task("[cyan]Stopping app...", total=None)
        stop_app(workspace, app_name)
        progress.update(task, completed=True)
    
    console.print(f"[bold green]✅ App stopped![/bold green]")


@app.command("delete")
@click.option(
    "--app-name",
    type=str,
    default="livecoding-agent",
    help="Name of the Databricks App",
)
@click.option(
    "--yes", "-y",
    is_flag=True,
    help="Skip confirmation prompt",
)
@click.pass_context
def app_delete(ctx, app_name: str, yes: bool):
    """Delete a Databricks App."""
    from .deploy import delete_app
    
    if not yes:
        if not click.confirm(f"Are you sure you want to delete app '{app_name}'?"):
            console.print("[yellow]Cancelled.[/yellow]")
            return
    
    console.print(f"Deleting app: [cyan]{app_name}[/cyan]")
    
    workspace = get_workspace_client()
    
    if delete_app(workspace, app_name):
        console.print(f"[bold green]✅ App deleted![/bold green]")
    else:
        console.print(f"[bold red]❌ Failed to delete app[/bold red]")
        sys.exit(1)


@cli.command()
@click.option(
    "--host", "-h",
    type=str,
    default="0.0.0.0",
    help="Host to bind the server to",
)
@click.option(
    "--port", "-p",
    type=int,
    default=8000,
    help="Port to listen on",
)
@click.option(
    "--reload",
    is_flag=True,
    help="Enable auto-reload for development",
)
@click.pass_context
def serve(ctx, host: str, port: int, reload: bool):
    """Start the FastAPI server with SSE streaming.

    This runs the agent as a REST API server that:
    1. Exposes /generate endpoint for notebook generation
    2. Exposes /generate/stream for SSE streaming of all events
    3. Streams node status, Chain-of-Thought reasoning, and progress to UI

    The server keeps Databricks validation tools working - it will run
    validation jobs on Databricks when generating notebooks.

    Example:
        livecoding serve --port 8000
        livecoding serve --reload  # For development

    Then connect from your UI:
        POST /generate/stream with config to get SSE events
        GET /health to check server status
    """
    from .server import run_server
    
    console.print(Panel.fit(
        "[bold blue]Live Coding Agent - API Server[/bold blue]",
        border_style="blue",
    ))
    
    console.print(f"\n[bold]Starting server...[/bold]")
    console.print(f"  Host: [cyan]{host}[/cyan]")
    console.print(f"  Port: [cyan]{port}[/cyan]")
    console.print(f"  Reload: [cyan]{reload}[/cyan]")
    
    console.print(f"\n[bold]Endpoints:[/bold]")
    console.print(f"  Health:    [green]http://{host}:{port}/health[/green]")
    console.print(f"  Generate:  [green]http://{host}:{port}/generate[/green]")
    console.print(f"  Stream:    [green]http://{host}:{port}/generate/stream[/green]")
    console.print(f"  Docs:      [green]http://{host}:{port}/docs[/green]")
    
    console.print(f"\n[dim]Press Ctrl+C to stop[/dim]\n")
    
    run_server(host=host, port=port, reload=reload)


def main():
    """Main entry point."""
    cli()


if __name__ == "__main__":
    main()
