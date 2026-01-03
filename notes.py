"""
Note fetching and parsing for corpus CLI.

Handles walking the vault directory, parsing markdown files,
and extracting frontmatter metadata.
"""

import logging
import re
from functools import cached_property
from pathlib import Path

import yaml
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)


class Note(BaseModel):
    """Represents a markdown note from the vault."""

    path: Path
    content: str
    tags: list[str] = Field(default_factory=list)

    @property
    def name(self) -> str:
        """Note name without extension (used for wikilinks)."""
        return self.path.stem

    @cached_property
    def body(self) -> str:
        """Note content without frontmatter."""
        if self.content.startswith("---"):
            # Find closing --- and return everything after
            match = re.match(r"^---\n.*?\n---\n?", self.content, re.DOTALL)
            if match:
                return self.content[match.end():]
        return self.content


def parse_frontmatter(content: str) -> dict:
    """
    Extract YAML frontmatter from markdown content.

    Args:
        content: Raw markdown content

    Returns:
        Parsed frontmatter as dict, or empty dict if none found
    """
    if not content.startswith("---"):
        return {}

    # Find the closing ---
    match = re.match(r"^---\n(.*?)\n---", content, re.DOTALL)
    if not match:
        return {}

    try:
        return yaml.safe_load(match.group(1)) or {}
    except yaml.YAMLError as e:
        logger.warning(f"Failed to parse frontmatter: {e}")
        return {}


def extract_tags(frontmatter: dict) -> list[str]:
    """
    Extract tags from frontmatter.

    Handles both formats:
    - tags: [tag1, tag2]
    - tags:
        - tag1
        - tag2
    """
    tags = frontmatter.get("tags", [])

    # Handle single tag as string
    if isinstance(tags, str):
        return [tags]

    return list(tags) if tags else []


def fetch_notes(vault_path: Path, exclude: list[str]) -> list[Note]:
    """
    Fetch all markdown notes from the vault.

    Args:
        vault_path: Path to the Obsidian vault root
        exclude: List of directory/file patterns to exclude

    Returns:
        List of Note objects
    """
    notes = []

    for md_file in vault_path.rglob("*.md"):
        # Check if any part of the path matches an exclude pattern
        relative_path = md_file.relative_to(vault_path)
        if any(part in exclude for part in relative_path.parts):
            logger.debug(f"Excluding: {relative_path}")
            continue

        try:
            content = md_file.read_text(encoding="utf-8")
        except Exception as e:
            logger.warning(f"Failed to read {md_file}: {e}")
            continue

        frontmatter = parse_frontmatter(content)
        tags = extract_tags(frontmatter)

        notes.append(Note(path=md_file, content=content, tags=tags))
        logger.debug(f"Loaded: {relative_path} (tags: {tags})")

    logger.info(f"Loaded {len(notes)} notes from vault")
    return notes


def _tag_matches(note_tag: str, filter_tag: str) -> bool:
    """
    Check if a note tag matches the filter tag.

    Supports nested tags: filtering by "reflexiones" matches both
    "reflexiones" and "reflexiones/work".
    """
    return note_tag == filter_tag or note_tag.startswith(f"{filter_tag}/")


def filter_by_tag(notes: list[Note], tag: str) -> list[Note]:
    """
    Filter notes that contain a specific tag (including nested tags).

    Args:
        notes: List of notes to filter
        tag: Tag to filter by (without # prefix)

    Returns:
        Notes containing the specified tag or any nested variant
    """
    # Remove # prefix if present
    tag = tag.lstrip("#")

    filtered = [n for n in notes if any(_tag_matches(t, tag) for t in n.tags)]
    logger.info(f"Filtered to {len(filtered)} notes with tag '{tag}'")
    return filtered

