"""
Policy Document Loader.

Reads and validates the raw trendly_policy.md file.
"""

from pathlib import Path
from typing import Optional
from app.core.exceptions import ConfigurationException
from app.core.logging import logger

DEFAULT_POLICY_PATH = "data/trendly_policy.md"


class PolicyLoader:
    """Loads and validates policy document text."""

    def __init__(self, file_path: Optional[str] = None):
        self.file_path = Path(file_path or DEFAULT_POLICY_PATH)

    def load_policy(self) -> str:
        """
        Read raw markdown text from trendly_policy.md.

        Raises ConfigurationException if the file is missing or unreadable.
        """
        if not self.file_path.exists():
            logger.error(f"Policy document file missing at: {self.file_path}")
            raise ConfigurationException(f"Policy document file not found at '{self.file_path}'")

        try:
            with open(self.file_path, "r", encoding="utf-8") as f:
                content = f.read()

            if not content.strip():
                logger.warning(f"Policy document at '{self.file_path}' is empty")
                raise ConfigurationException(f"Policy document at '{self.file_path}' is empty")

            logger.info(f"Successfully loaded policy document from '{self.file_path}' ({len(content)} characters)")
            return content
        except Exception as e:
            if isinstance(e, ConfigurationException):
                raise
            logger.error(f"Failed to read policy document at '{self.file_path}': {str(e)}")
            raise ConfigurationException(f"Failed to read policy document at '{self.file_path}': {str(e)}") from e
