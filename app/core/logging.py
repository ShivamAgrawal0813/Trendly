"""
Centralized Logging Module.

Provides structured logging with support for request correlation,
timestamps, log levels, and module contextual details.
"""

import logging
import sys
from typing import Any, Dict


class StructuredFormatter(logging.Formatter):
    """Custom formatter producing clean, structured log strings."""

    def format(self, record: logging.LogRecord) -> str:
        log_data: Dict[str, Any] = {
            "timestamp": self.formatTime(record, self.datefmt),
            "level": record.levelname,
            "module": record.module,
            "message": record.getMessage(),
        }

        # Include contextual fields if present
        if hasattr(record, "session_id"):
            log_data["session_id"] = getattr(record, "session_id")
        if hasattr(record, "trace_id"):
            log_data["trace_id"] = getattr(record, "trace_id")
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)

        return (
            f"[{log_data['timestamp']}] [{log_data['level']}] [{log_data['module']}] "
            f"{log_data['message']}"
        )


def setup_logging(level: str = "INFO") -> logging.Logger:
    """Configure and initialize application logger."""
    logger = logging.getLogger("trendly")
    logger.setLevel(getattr(logging, level.upper(), logging.INFO))

    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setLevel(getattr(logging, level.upper(), logging.INFO))
        formatter = StructuredFormatter(datefmt="%Y-%m-%dT%H:%M:%SZ")
        handler.setFormatter(formatter)
        logger.addHandler(handler)

    return logger


logger = setup_logging()
