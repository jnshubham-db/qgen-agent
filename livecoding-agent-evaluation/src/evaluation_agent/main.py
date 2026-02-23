"""Main CLI entry point for the Evaluation Agent using Click."""

import json
import logging
import sys
import warnings
from pathlib import Path
from typing import Optional

import click
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table

logging.getLogger("mlflow").setLevel(logging.WARNING)
logging.getLogger("alembic").setLevel(logging.WARNING)

warnings.filterwarnings("ignore", message=".*Pydantic serializer warnings.*")
warnings.filterwarnings("ignore", message=".*PydanticSerializationUnexpectedValue.*")

from .config import settings, configure_dspy, get_workspace_client
from .graph import WorkflowError, run_agent
from .logger import (
    LogLevel,
    log_databricks_connection,
    log_debug,
    log_error,
    log_info,
    setup_logger,
)
from .models import EvaluationConfig

console = Console()


@click.group()
@click.version_option(version="0.1.0")
@click.option("--debug", is_flag=True, help="Enable debug mode with detailed logging")
@click.pass_context
def cli(ctx, debug: bool):
    """Evaluation Agent for Databricks Live-Coding Interviews.

    Evaluate candidate notebook submissions against grading rubrics
    using AI-powered assessment.
    """
    ctx.ensure_object(dict)
    ctx.obj["debug"] = debug

    log_level = LogLevel.DEBUG if debug else LogLevel.INFO
    setup_logger(level=log_level, show_path=debug)


@cli.command()
@click.option(
    "--dbc-file", "-f",
    type=click.Path(exists=True, path_type=Path),
    required=True,
    help="Path to the .dbc archive file containing candidate's answer notebooks",
)
@click.option(
    "--rubric", "-r",
    type=click.Path(exists=True, path_type=Path),
    required=True,
    help="Path to the rubric JSON file with grading criteria",
)
@click.option(
    "--candidate", "-n",
    type=str,
    required=True,
    help="Name of the candidate being evaluated",
)
@click.option(
    "--dest-dir", "-d",
    type=str,
    default="/Shared/ImportedFromDBC",
    help="Destination directory in Databricks workspace for DBC expansion",
)
@click.option(
    "--max-retries",
    type=int,
    default=3,
    help="Maximum judge re-evaluation attempts per section",
)
@click.option(
    "--output", "-o",
    type=click.Path(path_type=Path),
    default=None,
    help="Output file path for the evaluation JSON (default: stdout)",
)
@click.option(
    "--verbose", "-v",
    is_flag=True,
    help="Enable verbose output",
)
@click.pass_context
def evaluate(
    ctx,
    dbc_file: Path,
    rubric: Path,
    candidate: str,
    dest_dir: str,
    max_retries: int,
    output: Optional[Path],
    verbose: bool,
):
    """Evaluate a candidate's notebook submission.

    Uploads the DBC archive to Databricks, reads notebooks, evaluates
    each section against the rubric using AI, and produces a scored report.

    Example:
        evaluate --dbc-file submission.dbc --rubric rubric/set_1.json --candidate "John Doe"
    """
    debug = ctx.obj.get("debug", False)

    if verbose and not debug:
        setup_logger(level=LogLevel.DEBUG, show_path=True)

    console.print(Panel.fit(
        "[bold blue]Evaluation Agent[/bold blue]\n"
        "AI-powered interview notebook grading",
        border_style="blue",
    ))

    log_info("Starting evaluation...")

    config = EvaluationConfig(
        dbc_file_path=str(dbc_file),
        rubric_file_path=str(rubric),
        candidate_name=candidate,
        dest_dir=dest_dir,
        max_judge_retries=max_retries,
    )

    # Display configuration
    config_table = Table(title="Evaluation Configuration", show_header=False, border_style="dim")
    config_table.add_column("Setting", style="cyan")
    config_table.add_column("Value", style="green")
    config_table.add_row("Candidate", candidate)
    config_table.add_row("DBC File", str(dbc_file))
    config_table.add_row("Rubric", str(rubric))
    config_table.add_row("Destination", dest_dir)
    config_table.add_row("Max Retries", str(max_retries))
    console.print(config_table)
    console.print()

    try:
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            task = progress.add_task("[cyan]Running evaluation workflow...", total=None)
            result = run_agent(config)
            progress.update(task, completed=True)

        console.print("\n[bold green]Evaluation Complete![/bold green]\n")

        # Display results table
        results_table = Table(title="Section Results", border_style="green")
        results_table.add_column("Section", style="cyan")
        results_table.add_column("Score", justify="center")
        results_table.add_column("Judge", justify="center")
        results_table.add_column("Attempts", justify="center")

        for section_name, section_eval in result.section_evaluations.items():
            judge_status = "[green]ACCEPTED[/green]" if section_eval.judge_valid else "[red]REJECTED[/red]"
            results_table.add_row(
                section_name,
                f"{section_eval.total_obtained:.1f}/{section_eval.total_max:.1f} ({section_eval.percentage:.1f}%)",
                judge_status,
                str(section_eval.judge_attempts),
            )

        console.print(results_table)

        # Display final score
        console.print(f"\n[bold]Final Weighted Score: [cyan]{result.finalScore}%[/cyan][/bold]")

        # Display summary
        console.print(Panel(
            f"[bold]Overall Feedback:[/bold]\n{result.summary.overall_feedback}\n\n"
            f"[bold green]Strengths:[/bold green]\n{result.summary.pros_strengths}\n\n"
            f"[bold red]Weaknesses:[/bold red]\n{result.summary.cons_weaknesses}",
            title="Evaluation Summary",
            border_style="blue",
        ))

        # Output JSON
        output_data = result.to_output_dict()
        output_json = json.dumps(output_data, indent=2)

        if output:
            output.parent.mkdir(parents=True, exist_ok=True)
            with open(output, "w") as f:
                f.write(output_json)
            console.print(f"\n[dim]Results written to: {output}[/dim]")
        else:
            console.print("\n[bold]Full JSON Output:[/bold]")
            console.print(output_json)

        # Show log file location
        from .logger import get_log_file_path
        log_file = get_log_file_path()
        if log_file:
            console.print(f"\n[dim]Full logs: {log_file}[/dim]")

        return 0

    except WorkflowError as e:
        console.print(f"\n[bold red]Workflow failed:[/bold red] {e}")
        console.print("[dim]The workflow stopped at the first failing step.[/dim]")

        from .logger import get_log_file_path
        log_file = get_log_file_path()
        if log_file:
            console.print(f"\n[dim]Full logs: {log_file}[/dim]")

        sys.exit(1)

    except Exception as e:
        console.print(f"\n[bold red]ERROR:[/bold red] {e}")
        if verbose or debug:
            console.print_exception()

        from .logger import get_log_file_path
        log_file = get_log_file_path()
        if log_file:
            console.print(f"\n[dim]Full logs: {log_file}[/dim]")

        return 1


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

    Verifies workspace access and LLM endpoint configuration.
    """
    import dspy

    debug = ctx.obj.get("debug", False)

    console.print(Panel.fit(
        "[bold blue]Evaluation Agent - Connection Test[/bold blue]",
        border_style="blue",
    ))

    # Step 1: Databricks
    console.print("\n[bold]Step 1:[/bold] Testing Databricks workspace connection...")
    try:
        workspace = get_workspace_client()
        current_user = workspace.current_user.me()
        console.print(f"  Connected to Databricks workspace")
        console.print(f"  User: {current_user.user_name}")
        console.print(f"  Host: {workspace.config.host}")
        log_databricks_connection(True, endpoint=workspace.config.host)
    except Exception as e:
        console.print(f"  Failed to connect: {e}")
        log_databricks_connection(False, error=str(e))
        sys.exit(1)

    # Step 2: DSPy
    console.print("\n[bold]Step 2:[/bold] Configuring DSPy...")
    try:
        lm = configure_dspy()
        console.print(f"  DSPy configured: {settings.databricks_llm_endpoint}")
    except Exception as e:
        console.print(f"  Failed: {e}")
        sys.exit(1)

    # Step 3: LLM test
    console.print(f"\n[bold]Step 3:[/bold] Testing LLM with: \"{query}\"")
    try:
        class SimpleQA(dspy.Signature):
            """Answer concisely."""
            question: str = dspy.InputField()
            answer: str = dspy.OutputField()

        predictor = dspy.ChainOfThought(SimpleQA)
        with console.status("[bold green]Waiting for response...[/bold green]"):
            result = predictor(question=query)

        console.print(f"  LLM responded!")
        console.print(Panel(result.answer, border_style="green"))
    except Exception as e:
        console.print(f"  LLM query failed: {e}")
        sys.exit(1)

    console.print("\n[bold green]All tests passed! Agent is ready.[/bold green]")
    console.print("Run [cyan]evaluate --help[/cyan] to see evaluation options.")


@cli.command()
@click.argument("rubric_file", type=click.Path(exists=True, path_type=Path))
def validate_rubric(rubric_file: Path):
    """Validate a rubric JSON file.

    Checks that the rubric is valid JSON with the expected structure.
    """
    from .models import Rubric

    try:
        with open(rubric_file) as f:
            data = json.load(f)

        rubric = Rubric.from_dict(data)

        console.print("[bold green]Rubric is valid![/bold green]")
        console.print(f"\nSections: {list(rubric.sections.keys())}")

        for section_name, section in rubric.sections.items():
            total = section.total_points
            console.print(
                f"  {section_name}: {len(section.questions)} questions, "
                f"{total} total points"
            )

    except json.JSONDecodeError as e:
        console.print(f"[bold red]Invalid JSON:[/bold red] {e}")
        sys.exit(1)
    except Exception as e:
        console.print(f"[bold red]Validation Error:[/bold red] {e}")
        sys.exit(1)


@cli.command()
@click.pass_context
def info(ctx):
    """Display current configuration and environment info."""
    import os

    console.print(Panel.fit(
        "[bold blue]Evaluation Agent - Configuration Info[/bold blue]",
        border_style="blue",
    ))

    env_vars = [
        "DATABRICKS_CONFIG_PROFILE",
        "DATABRICKS_HOST",
        "DATABRICKS_LLM_ENDPOINT",
    ]

    env_table = Table(show_header=True, border_style="dim")
    env_table.add_column("Variable", style="cyan")
    env_table.add_column("Value", style="green")

    for var in env_vars:
        value = os.environ.get(var, "[dim]Not set[/dim]")
        if "TOKEN" in var and value and value != "[dim]Not set[/dim]":
            value = value[:10] + "..."
        env_table.add_row(var, value)

    console.print(env_table)

    settings_table = Table(show_header=True, border_style="dim")
    settings_table.add_column("Setting", style="cyan")
    settings_table.add_column("Value", style="green")
    settings_table.add_row("LLM Endpoint", settings.databricks_llm_endpoint)
    settings_table.add_row("Max Judge Retries", str(settings.max_judge_retries))
    settings_table.add_row("Output Dir", str(settings.output_dir))

    console.print(settings_table)


def main():
    """Main entry point."""
    cli()


if __name__ == "__main__":
    main()
