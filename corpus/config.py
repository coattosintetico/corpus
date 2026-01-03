"""
Configuration loading for corpus CLI.

Loads settings from corpus.toml and API keys from .env files.
"""

import logging
import os
import tomllib
from pathlib import Path

from dotenv import load_dotenv
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)

DEFAULT_MODEL = "claude-sonnet-4-20250514"
DEFAULT_EXCLUDES = [".obsidian", "attachments", "templates"]


class Config(BaseModel):
    """Configuration for corpus CLI."""

    vault: Path
    model: str = DEFAULT_MODEL
    exclude: list[str] = Field(default_factory=lambda: DEFAULT_EXCLUDES.copy())
    default_tag: str | None = None
    anthropic_api_key: str | None = None


def find_config_file() -> Path | None:
    """
    Find corpus.toml in order of precedence:
    1. Repo root (relative to this package) - for editable installs
    2. Current directory
    3. ~/.config/corpus/corpus.toml
    """
    # __file__ is corpus/config.py, go up twice to reach repo root
    repo_root = Path(__file__).parent.parent

    locations = [
        repo_root / "corpus.toml",
        Path.cwd() / "corpus.toml",
        Path.home() / ".config" / "corpus" / "corpus.toml",
    ]

    for path in locations:
        if path.exists():
            logger.debug(f"Found config at: {path}")
            return path

    return None


def load_config() -> Config:
    """
    Load configuration from corpus.toml and environment variables.

    Raises:
        FileNotFoundError: If no corpus.toml is found.
        ValueError: If required 'vault' key is missing.
    """
    # Load .env file if present (searches current dir and parents)
    load_dotenv()

    config_path = find_config_file()
    if config_path is None:
        raise FileNotFoundError(
            "No corpus.toml found. Create one in the vault root or ~/.config/corpus/"
        )

    logger.debug(f"Loading config from: {config_path}")

    with open(config_path, "rb") as f:
        data = tomllib.load(f)

    # Vault path is required
    if "vault" not in data:
        raise ValueError("corpus.toml must contain 'vault' key with path to Obsidian vault")

    vault = Path(data["vault"]).expanduser().resolve()

    return Config(
        vault=vault,
        model=data.get("model", DEFAULT_MODEL),
        exclude=data.get("exclude", DEFAULT_EXCLUDES.copy()),
        default_tag=data.get("default_tag"),
        anthropic_api_key=os.getenv("ANTHROPIC_API_KEY"),
    )

