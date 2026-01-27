import logging
import sys
from typing import Optional

from .config import APP_NAME


class CustomFormatter(logging.Formatter):
    """Custom formatter that adds function/class name and uses a pipe-separated format."""

    COLORS = {
        "DEBUG": "\033[36m",    # Cyan
        "INFO": "\033[32m",     # Green
        "WARNING": "\033[33m",  # Yellow
        "ERROR": "\033[31m",    # Red
        "CRITICAL": "\033[35m", # Magenta
        "RESET": "\033[0m",     # Reset
    }

    def __init__(self, use_colors: bool = True):
        super().__init__()
        self.use_colors = use_colors

    def format(self, record: logging.LogRecord) -> str:
        timestamp = self.formatTime(record, "%Y-%m-%d %H:%M:%S")
        timestamp = f"{timestamp}.{int(record.msecs):03d}"
        level = record.levelname

        if self.use_colors and sys.stderr.isatty():
            level_color = self.COLORS.get(level, self.COLORS["RESET"])
            reset_color = self.COLORS["RESET"]
            colored_level = f"{level_color}{level:8s}{reset_color}"
        else:
            colored_level = f"{level:8s}"

        message = record.getMessage()
        log_line = f"{timestamp} | {APP_NAME:12s} | {colored_level} | {message}"

        if record.exc_info:
            log_line += "\n" + self.formatException(record.exc_info)

        return log_line


def setup_logger(
    name: Optional[str] = None,
    level: int = logging.INFO,
    use_colors: bool = True,
) -> logging.Logger:
    """Set up and configure a logger with custom formatting."""
    logger = logging.getLogger(name)
    logger.setLevel(level)

    if logger.handlers:
        logger.handlers.clear()

    console_handler = logging.StreamHandler(sys.stderr)
    console_handler.setLevel(level)
    console_handler.setFormatter(CustomFormatter(use_colors=use_colors))
    logger.addHandler(console_handler)
    logger.propagate = False

    return logger


logger = setup_logger(APP_NAME, level=logging.INFO)


def get_logger(name: Optional[str] = None) -> logging.Logger:
    """Get a logger instance."""
    if name is None:
        return logger
    return setup_logger(name)
