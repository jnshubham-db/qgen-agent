"""Logging configuration for the Live Coding Agent.

Provides structured logging with configurable verbosity levels
for debugging agent execution and DSPy interactions.
"""

import logging
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Optional

from rich.console import Console
from rich.logging import RichHandler
from rich.panel import Panel


class LogLevel(str, Enum):
    """Log level options."""
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"


# Section colors for consistent styling
SECTION_COLORS = {"SQL": "cyan", "Python": "green", "Spark": "magenta"}

# Module-level logger
_logger: Optional[logging.Logger] = None
_file_logger: Optional[logging.Logger] = None
_console: Optional[Console] = None
_debug_mode: bool = False
_log_file_path: Optional[Path] = None


def get_console() -> Console:
    """Get the shared Rich console."""
    global _console
    if _console is None:
        _console = Console()
    return _console


def set_debug_mode(enabled: bool):
    """Set debug mode for verbose logging."""
    global _debug_mode
    _debug_mode = enabled


def is_debug_mode() -> bool:
    """Check if debug mode is enabled."""
    return _debug_mode


def setup_logger(
    level: LogLevel = LogLevel.INFO,
    show_time: bool = True,
    show_path: bool = False,
    log_dir: str = "./logs",
) -> logging.Logger:
    """Set up the application logger with Rich formatting and file logging.
    
    Args:
        level: Logging level
        show_time: Whether to show timestamps
        show_path: Whether to show file paths (useful for debugging)
        log_dir: Directory for log files
        
    Returns:
        Configured logger instance
    """
    global _logger, _file_logger, _debug_mode, _log_file_path
    
    _debug_mode = (level == LogLevel.DEBUG)
    
    # Create logger
    logger = logging.getLogger("livecoding")
    logger.setLevel(logging.DEBUG)  # Capture all levels
    
    # Clear existing handlers
    logger.handlers.clear()
    
    # Add Rich handler for beautiful console output
    console_handler = RichHandler(
        console=get_console(),
        show_time=show_time,
        show_path=show_path,
        rich_tracebacks=True,
        tracebacks_show_locals=level == LogLevel.DEBUG,
        markup=True,
        log_time_format="[%H:%M:%S]",
    )
    console_handler.setLevel(getattr(logging, level.value))
    console_formatter = logging.Formatter("%(message)s")
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)
    
    # Add file handler for complete logs (no truncation)
    log_path = Path(log_dir)
    log_path.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    _log_file_path = log_path / f"livecoding_{timestamp}.log"
    
    file_handler = logging.FileHandler(_log_file_path, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)  # Log everything to file
    file_formatter = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    file_handler.setFormatter(file_formatter)
    logger.addHandler(file_handler)
    
    _logger = logger
    _file_logger = logger  # Same logger, different handlers
    
    # Log the file location
    logger.debug(f"Log file: {_log_file_path}")
    
    return logger


def get_log_file_path() -> Optional[Path]:
    """Get the current log file path."""
    return _log_file_path


def get_logger() -> logging.Logger:
    """Get the application logger.
    
    Returns:
        The configured logger, or creates one with INFO level if not set up.
    """
    global _logger
    if _logger is None:
        _logger = setup_logger(LogLevel.INFO)
    return _logger


def log_debug(message: str, **kwargs):
    """Log a debug message (only shown in debug mode)."""
    if _debug_mode:
        get_logger().debug(f"[dim]{message}[/dim]", **kwargs)


def log_info(message: str, **kwargs):
    """Log an info message."""
    get_logger().info(message, **kwargs)


def log_warning(message: str, **kwargs):
    """Log a warning message."""
    get_logger().warning(f"[yellow]{message}[/yellow]", **kwargs)


def log_error(message: str, **kwargs):
    """Log an error message."""
    get_logger().error(f"[red bold]{message}[/red bold]", **kwargs)


def log_section_header(section: str, phase: str):
    """Log a section header for visual separation.
    
    Args:
        section: Section name (SQL, Python, Spark)
        phase: Phase name (Generate, Validate, Fix)
    """
    color = SECTION_COLORS.get(section, "white")
    get_console().print(f"\n[bold {color}]━━━ {section}: {phase} ━━━[/bold {color}]")


# Status display configuration: (icon, color)
STATUS_STYLES = {
    "started": ("▶", "blue"),
    "completed": ("✓", "green"),
    "failed": ("✗", "red"),
    "retrying": ("↻", "yellow"),
    "skipped": ("⏭", "dim"),
}


def log_step(step_name: str, section: Optional[str] = None, status: str = "started"):
    """Log a workflow step.
    
    Args:
        step_name: Name of the step
        section: Optional section name (SQL, Python, Spark)
        status: Step status (started, completed, failed, retrying)
    """
    icon, s_color = STATUS_STYLES.get(status, ("•", "white"))
    
    if section:
        sec_color = SECTION_COLORS.get(section, "white")
        log_info(f"[{sec_color}]{section}[/{sec_color}] [{s_color}]{icon} {step_name}[/{s_color}]")
    else:
        log_info(f"[{s_color}]{icon} {step_name}[/{s_color}]")


def log_dspy_call(signature_name: str, inputs: dict, outputs: Optional[dict] = None):
    """Log a DSPy signature call for debugging.
    
    Args:
        signature_name: Name of the DSPy signature
        inputs: Input parameters
        outputs: Optional output results
    """
    if not _debug_mode:
        return
        
    log_debug(f"DSPy.{signature_name}")
    for key, value in inputs.items():
        value_str = str(value)
        if len(value_str) > 100:
            value_str = value_str[:100] + "..."
        log_debug(f"  → {key}: {value_str}")
    
    if outputs:
        for key, value in outputs.items():
            value_str = str(value)
            if len(value_str) > 100:
                value_str = value_str[:100] + "..."
            log_debug(f"  ← {key}: {value_str}")


def log_validation(section: str, passed: bool, error: Optional[str] = None):
    """Log a validation result.
    
    Args:
        section: Section being validated
        passed: Whether validation passed
        error: Error message if failed
    """
    # Handle compound section names like "SQL (Databricks)"
    base_section = section.split()[0] if " " in section else section
    color = SECTION_COLORS.get(base_section, "white")
    
    if passed:
        log_info(f"[{color}]{section}[/{color}] [green]✓ Passed[/green]")
    else:
        # Truncate for console display
        error_msg = (error[:77] + "...") if error and len(error) > 80 else (error or "Unknown")
        log_warning(f"[{color}]{section}[/{color}] [red]✗ Failed[/red]: {error_msg}")
        
        # Log full error to file (no truncation)
        if error and _logger:
            _logger.debug(f"[FULL ERROR] {section}: {error}")


def log_full_error(section: str, error: str, context: str = ""):
    """Log a full error message to the log file without truncation.
    
    Args:
        section: Section name
        error: Full error message
        context: Optional additional context
    """
    if _logger:
        msg = f"[{section}] ERROR: {error}"
        if context:
            msg += f"\nContext: {context}"
        _logger.debug(msg)


def log_databricks_connection(success: bool, endpoint: Optional[str] = None, error: Optional[str] = None):
    """Log Databricks connection status.
    
    Args:
        success: Whether connection succeeded
        endpoint: The endpoint being connected to
        error: Error message if failed
    """
    if success:
        log_info(f"[green]✓[/green] Databricks connected: {endpoint}")
    else:
        log_error(f"Databricks connection failed: {error}")


def log_fix(section: str, question_num: int, fixed: bool, explanation: str = ""):
    """Log a code fix attempt.
    
    Args:
        section: Section name
        question_num: Question number
        fixed: Whether fix was successful
        explanation: Brief explanation of the fix
    """
    color = SECTION_COLORS.get(section, "white")
    
    if fixed:
        explanation = (explanation[:57] + "...") if len(explanation) > 60 else explanation
        log_info(f"[{color}]{section}[/{color}] Q{question_num} [yellow]fixed[/yellow]: {explanation}")
    else:
        log_warning(f"[{color}]{section}[/{color}] Q{question_num} fix failed")


def log_summary(sql_passed: bool, python_passed: bool, spark_passed: bool,
                sql_retries: int, python_retries: int, spark_retries: int):
    """Log a summary panel at the end.
    
    Args:
        sql_passed, python_passed, spark_passed: Pass status for each section
        sql_retries, python_retries, spark_retries: Retry counts
    """
    console = get_console()
    
    def status_text(passed: bool, retries: int) -> str:
        icon = "✓" if passed else "✗"
        color = "green" if passed else "red"
        return f"[{color}]{icon}[/{color}] ({retries} retries)"
    
    lines = [
        f"[cyan]SQL:[/cyan]    {status_text(sql_passed, sql_retries)}",
        f"[green]Python:[/green] {status_text(python_passed, python_retries)}",
        f"[magenta]Spark:[/magenta]  {status_text(spark_passed, spark_retries)}",
    ]
    
    all_passed = sql_passed and python_passed and spark_passed
    overall = "[green bold]SUCCESS[/green bold]" if all_passed else "[yellow bold]PARTIAL[/yellow bold]"
    lines.append(f"\nOverall: {overall}")
    
    panel = Panel(
        "\n".join(lines),
        title="[bold]Results[/bold]",
        border_style="green" if all_passed else "yellow",
    )
    console.print(panel)
