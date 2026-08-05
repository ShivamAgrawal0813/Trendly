"""
Prompts Loader Module.

Loads and caches agent system prompts from markdown files.
"""

from pathlib import Path

PROMPTS_DIR = Path(__file__).parent / "prompts"


def load_prompt_file(filename: str) -> str:
    """Load text content from a markdown prompt file."""
    file_path = PROMPTS_DIR / filename
    if not file_path.exists():
        return f"System prompt file '{filename}' missing."
    return file_path.read_text(encoding="utf-8").strip()


def get_system_prompt() -> str:
    return load_prompt_file("system.md")


def get_planner_prompt() -> str:
    return load_prompt_file("planner.md")


def get_responder_prompt() -> str:
    return load_prompt_file("responder.md")


def get_safety_prompt() -> str:
    return load_prompt_file("safety.md")
