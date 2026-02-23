"""Logging configuration for the Evaluation Agent.

Two output targets:
    1. Console — uses Rich markup for colour / icons.
    2. Log file — plain text with Rich tags stripped.
"""

import logging
import re
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Optional

from rich.console import Console
from rich.logging import RichHandler

_RICH_TAG_RE = re.compile(r"\[/?[a-zA-Z_ ]+\]")


class LogLevel(str, Enum):
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"


SECTION_COLORS = {
    "SQL": "cyan",
    "Python": "green",
    "Spark": "magenta",
    "Scala": "yellow",
}

_logger: Optional[logging.Logger] = None
_console: Optional[Console] = None
_debug_mode: bool = False
_log_file_path: Optional[Path] = None


def _strip_rich_tags(message: str) -> str:
    """Remove Rich markup tags so log-file output is plain text."""
    return _RICH_TAG_RE.sub("", message)


class _PlainFileFormatter(logging.Formatter):
    """Formatter that strips Rich markup before writing to the log file."""

    def format(self, record: logging.LogRecord) -> str:
        record = logging.makeLogRecord(record.__dict__)
        record.msg = _strip_rich_tags(str(record.msg))
        return super().format(record)


def get_console() -> Console:
    global _console
    if _console is None:
        _console = Console()
    return _console


def set_debug_mode(enabled: bool):
    global _debug_mode
    _debug_mode = enabled


def is_debug_mode() -> bool:
    return _debug_mode


def setup_logger(
    level: LogLevel = LogLevel.INFO,
    show_time: bool = True,
    show_path: bool = False,
    log_dir: str = "./logs",
) -> logging.Logger:
    """Set up the application logger with Rich formatting and file logging."""
    global _logger, _debug_mode, _log_file_path

    _debug_mode = level == LogLevel.DEBUG

    logger = logging.getLogger("evaluation")
    logger.setLevel(logging.DEBUG)
    logger.handlers.clear()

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
    console_handler.setFormatter(logging.Formatter("%(message)s"))
    logger.addHandler(console_handler)

    log_path = Path(log_dir)
    log_path.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    _log_file_path = log_path / f"evaluation_{timestamp}.log"

    file_handler = logging.FileHandler(_log_file_path, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(
        _PlainFileFormatter(
            "%(asctime)s | %(levelname)-8s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
    )
    logger.addHandler(file_handler)

    _logger = logger
    logger.debug(f"Log file: {_log_file_path}")

    return logger


def get_log_file_path() -> Optional[Path]:
    return _log_file_path


def get_logger() -> logging.Logger:
    global _logger
    if _logger is None:
        _logger = setup_logger(LogLevel.INFO)
    return _logger


def log_debug(message: str, **kwargs):
    """Write a DEBUG-level message.

    Always sent to the log file (file handler is DEBUG-level).
    Only shown on the console when --debug is active.
    """
    get_logger().debug(f"[dim]{message}[/dim]", **kwargs)


def log_info(message: str, **kwargs):
    get_logger().info(message, **kwargs)


def log_warning(message: str, **kwargs):
    get_logger().warning(f"[yellow]{message}[/yellow]", **kwargs)


def log_error(message: str, **kwargs):
    get_logger().error(f"[red bold]{message}[/red bold]", **kwargs)


def log_section_header(section: str, phase: str):
    color = SECTION_COLORS.get(section, "white")
    get_logger().info(f"[bold {color}]━━━ {section}: {phase} ━━━[/bold {color}]")
    get_console().print(f"\n[bold {color}]━━━ {section}: {phase} ━━━[/bold {color}]")


def log_step(step_name: str, section: Optional[str] = None, status: str = "started"):
    STATUS_STYLES = {
        "started": ("▶", "blue"),
        "completed": ("✓", "green"),
        "failed": ("✗", "red"),
        "retrying": ("↻", "yellow"),
    }
    icon, s_color = STATUS_STYLES.get(status, ("•", "white"))
    if section:
        sec_color = SECTION_COLORS.get(section, "white")
        log_info(f"[{sec_color}]{section}[/{sec_color}] [{s_color}]{icon} {step_name}[/{s_color}]")
    else:
        log_info(f"[{s_color}]{icon} {step_name}[/{s_color}]")


def log_databricks_connection(success: bool, endpoint: Optional[str] = None, error: Optional[str] = None):
    if success:
        log_info(f"[green]✓[/green] Databricks connected: {endpoint}")
    else:
        log_error(f"Databricks connection failed: {error}")
