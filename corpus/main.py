"""
corpus CLI - Enrich interconnected Markdown notes (Obsidian vault).

Commands:
- find-links: Find notes that could be linked from a given note
- find-duplicates: Find redundant information across notes
- suggest-title: Suggest a title for a note based on content and vault style
"""

import logging
from pathlib import Path

import typer

from . import llm
from .config import load_config
from .notes import Note, fetch_notes, filter_by_tag, parse_frontmatter, extract_tags

app = typer.Typer(
    name="corpus",
    help="Enrich interconnected Markdown notes in an Obsidian vault.",
)
logger = logging.getLogger(__name__)


def setup_logging(debug: bool) -> None:
    """Configure logging level based on debug flag."""
    level = logging.DEBUG if debug else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(levelname)s: %(message)s",
    )


@app.command()
def find_links(
    note_path: Path = typer.Argument(..., help="Path to the note (relative or absolute)"),
    tag: str = typer.Option(None, "--tag", "-t", help="Only consider notes with this tag"),
    model: str = typer.Option(None, "--model", "-m", help="Override the default LLM model"),
    debug: bool = typer.Option(False, "--debug", help="Enable debug-level logging"),
) -> None:
    """
    Find notes that could be linked from the given note.

    Analyzes the note content and suggests contextual links to other notes
    in the vault, Wikipedia-style.
    """
    setup_logging(debug)
    config = load_config()
    effective_model = model or config.model

    logger.debug(f"Vault: {config.vault}")
    logger.debug(f"Model: {effective_model}")

    # Check API key
    if not config.anthropic_api_key:
        logger.error("ANTHROPIC_API_KEY not set in .env file")
        raise typer.Exit(1)

    # Fetch all notes from vault
    all_notes = fetch_notes(config.vault, config.exclude)

    # Filter by tag (CLI flag takes precedence over config default)
    effective_tag = tag or config.default_tag
    if effective_tag:
        candidate_notes = filter_by_tag(all_notes, effective_tag)
    else:
        candidate_notes = all_notes

    # Read target note
    target_path = note_path if note_path.is_absolute() else Path.cwd() / note_path
    if not target_path.exists():
        logger.error(f"Note not found: {target_path}")
        raise typer.Exit(1)

    target_content = target_path.read_text(encoding="utf-8")
    frontmatter = parse_frontmatter(target_content)
    target_note = Note(
        path=target_path,
        content=target_content,
        tags=extract_tags(frontmatter),
    )

    logger.info(f"Finding links for: {target_note.name}")
    logger.info(f"Searching across {len(candidate_notes)} notes...")

    # Call LLM for suggestions
    result = llm.find_links(
        target_note=target_note,
        candidate_notes=candidate_notes,
        model=effective_model,
        api_key=config.anthropic_api_key,
    )

    logger.info("\n" + result)


@app.command()
def find_duplicates(
    note_path: Path = typer.Argument(..., help="Path to the note (relative or absolute)"),
    tag: str = typer.Option(None, "--tag", "-t", help="Only consider notes with this tag"),
    model: str = typer.Option(None, "--model", "-m", help="Override the default LLM model"),
    debug: bool = typer.Option(False, "--debug", help="Enable debug-level logging"),
) -> None:
    """
    Find redundant information across notes.

    Detects repeated ideas, notes that could be merged, and barely sketched
    ideas that are expanded elsewhere.
    """
    setup_logging(debug)
    config = load_config()
    effective_model = model or config.model

    logger.debug(f"Vault: {config.vault}")
    logger.debug(f"Model: {effective_model}")

    # Check API key
    if not config.anthropic_api_key:
        logger.error("ANTHROPIC_API_KEY not set in .env file")
        raise typer.Exit(1)

    # Fetch all notes from vault
    all_notes = fetch_notes(config.vault, config.exclude)

    # Filter by tag (CLI flag takes precedence over config default)
    effective_tag = tag or config.default_tag
    if effective_tag:
        candidate_notes = filter_by_tag(all_notes, effective_tag)
    else:
        candidate_notes = all_notes

    # Read target note
    target_path = note_path if note_path.is_absolute() else Path.cwd() / note_path
    if not target_path.exists():
        logger.error(f"Note not found: {target_path}")
        raise typer.Exit(1)

    target_content = target_path.read_text(encoding="utf-8")
    frontmatter = parse_frontmatter(target_content)
    target_note = Note(
        path=target_path,
        content=target_content,
        tags=extract_tags(frontmatter),
    )

    logger.info(f"Finding duplicates for: {target_note.name}")
    logger.info(f"Comparing against {len(candidate_notes)} notes...")

    # Call LLM for duplicate detection
    result = llm.find_duplicates(
        target_note=target_note,
        candidate_notes=candidate_notes,
        model=effective_model,
        api_key=config.anthropic_api_key,
    )

    logger.info("\n" + result)


@app.command()
def suggest_title(
    note_path: Path = typer.Argument(..., help="Path to the note (relative or absolute)"),
    tag: str = typer.Option(None, "--tag", "-t", help="Sample titles from notes with this tag"),
    model: str = typer.Option(None, "--model", "-m", help="Override the default LLM model"),
    debug: bool = typer.Option(False, "--debug", help="Enable debug-level logging"),
) -> None:
    """
    Suggest a title for a note based on its content.

    Analyzes the note content and samples existing notes to infer the
    vault's title style, then generates matching title suggestions.
    """
    setup_logging(debug)
    config = load_config()
    effective_model = model or config.model

    logger.debug(f"Vault: {config.vault}")
    logger.debug(f"Model: {effective_model}")

    # Check API key
    if not config.anthropic_api_key:
        logger.error("ANTHROPIC_API_KEY not set in .env file")
        raise typer.Exit(1)

    # Fetch notes to sample title style from
    all_notes = fetch_notes(config.vault, config.exclude)

    # Filter by tag (CLI flag takes precedence over config default)
    effective_tag = tag or config.default_tag
    if effective_tag:
        sample_notes = filter_by_tag(all_notes, effective_tag)
    else:
        sample_notes = all_notes

    # Read target note
    target_path = note_path if note_path.is_absolute() else Path.cwd() / note_path
    if not target_path.exists():
        logger.error(f"Note not found: {target_path}")
        raise typer.Exit(1)

    target_content = target_path.read_text(encoding="utf-8")
    frontmatter = parse_frontmatter(target_content)
    target_note = Note(
        path=target_path,
        content=target_content,
        tags=extract_tags(frontmatter),
    )

    logger.info(f"Suggesting title for: {target_note.name}")
    logger.info(f"Sampling style from {len(sample_notes)} notes...")

    # Call LLM for title suggestions
    result = llm.suggest_title(
        target_note=target_note,
        sample_notes=sample_notes,
        model=effective_model,
        api_key=config.anthropic_api_key,
    )

    logger.info("\n" + result)


if __name__ == "__main__":
    app()
