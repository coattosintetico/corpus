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

app = typer.Typer(
    name="corpus",
    help="Enrich interconnected Markdown notes in an Obsidian vault.",
)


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
    model: str = typer.Option(None, "--model", "-m", help="Override the default LLM model"),
    debug: bool = typer.Option(False, "--debug", help="Enable debug-level logging"),
) -> None:
    """
    Find notes that could be linked from the given note.

    Analyzes the note content and suggests contextual links to other notes
    in the vault, Wikipedia-style.
    """
    setup_logging(debug)
    logging.debug(f"Finding links for: {note_path}")
    logging.debug(f"Model override: {model}")

    typer.echo(f"Finding links for: {note_path}")
    # TODO: Implement find-links logic


@app.command()
def find_duplicates(
    note_path: Path = typer.Argument(..., help="Path to the note (relative or absolute)"),
    model: str = typer.Option(None, "--model", "-m", help="Override the default LLM model"),
    debug: bool = typer.Option(False, "--debug", help="Enable debug-level logging"),
) -> None:
    """
    Find redundant information across notes.

    Detects repeated ideas, notes that could be merged, and barely sketched
    ideas that are expanded elsewhere.
    """
    setup_logging(debug)
    logging.debug(f"Finding duplicates for: {note_path}")
    logging.debug(f"Model override: {model}")

    typer.echo(f"Finding duplicates for: {note_path}")
    # TODO: Implement find-duplicates logic


@app.command()
def suggest_title(
    note_path: Path = typer.Argument(..., help="Path to the note (relative or absolute)"),
    model: str = typer.Option(None, "--model", "-m", help="Override the default LLM model"),
    debug: bool = typer.Option(False, "--debug", help="Enable debug-level logging"),
) -> None:
    """
    Suggest a title for a note based on its content.

    Analyzes the note content and samples existing notes to infer the
    vault's title style, then generates matching title suggestions.
    """
    setup_logging(debug)
    logging.debug(f"Suggesting title for: {note_path}")
    logging.debug(f"Model override: {model}")

    typer.echo(f"Suggesting title for: {note_path}")
    # TODO: Implement suggest-title logic


if __name__ == "__main__":
    app()
