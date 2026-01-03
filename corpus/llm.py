"""
LLM integration for corpus CLI.

Handles Anthropic API calls and prompt formatting.
"""

import logging
from pathlib import Path

import anthropic

from .notes import Note

logger = logging.getLogger(__name__)

PROMPTS_DIR = Path(__file__).parent / "prompts"


def load_prompt(name: str) -> str:
    """
    Load a prompt template from the prompts directory.

    Args:
        name: Prompt file name (without .txt extension)

    Returns:
        Prompt template string
    """
    prompt_path = PROMPTS_DIR / f"{name}.txt"
    return prompt_path.read_text(encoding="utf-8")


def format_notes_for_prompt(notes: list[Note]) -> str:
    """
    Format a list of notes for inclusion in a prompt.

    Args:
        notes: List of notes to format

    Returns:
        Formatted string with note names and brief content preview
    """
    formatted = []
    for note in notes:
        # Include note name and body
        formatted.append(f"- [[{note.name}]]: {note.body.replace('\n', ' ').strip()}")

    return "\n".join(formatted)


def find_links(
    target_note: Note,
    candidate_notes: list[Note],
    model: str,
    api_key: str,
) -> str:
    """
    Find notes that could be linked from the target note.

    Args:
        target_note: The note to analyze
        candidate_notes: Notes that could be linked to
        model: Anthropic model to use
        api_key: Anthropic API key

    Returns:
        LLM response with link suggestions
    """
    # Load and format prompt
    prompt_template = load_prompt("find_links")

    # Exclude target note from candidates
    candidates = [n for n in candidate_notes if n.path != target_note.path]

    prompt = prompt_template.format(
        target_title=target_note.name,
        target_content=target_note.body,
        available_notes=format_notes_for_prompt(candidates),
    )

    logger.debug(f"Prompt length: {len(prompt)} chars")

    # Call Anthropic API
    client = anthropic.Anthropic(api_key=api_key)

    message = client.messages.create(
        model=model,
        max_tokens=2048,
        messages=[{"role": "user", "content": prompt}],
    )

    return message.content[0].text


def find_duplicates(
    target_note: Note,
    candidate_notes: list[Note],
    model: str,
    api_key: str,
) -> str:
    """
    Find redundant information between target note and other notes.

    Args:
        target_note: The note to analyze
        candidate_notes: Notes to compare against
        model: Anthropic model to use
        api_key: Anthropic API key

    Returns:
        LLM response with duplication findings
    """
    prompt_template = load_prompt("find_duplicates")

    # Exclude target note from candidates
    candidates = [n for n in candidate_notes if n.path != target_note.path]

    prompt = prompt_template.format(
        target_title=target_note.name,
        target_content=target_note.body,
        available_notes=format_notes_for_prompt(candidates),
    )

    logger.debug(f"Prompt length: {len(prompt)} chars")

    client = anthropic.Anthropic(api_key=api_key)

    message = client.messages.create(
        model=model,
        max_tokens=2048,
        messages=[{"role": "user", "content": prompt}],
    )

    return message.content[0].text


def format_titles_for_prompt(notes: list[Note]) -> str:
    """
    Format note titles for the suggest-title prompt.

    Args:
        notes: List of notes

    Returns:
        Formatted string with just the note titles
    """
    return "\n".join(f"- {note.name}" for note in notes)


def suggest_title(
    target_note: Note,
    sample_notes: list[Note],
    model: str,
    api_key: str,
) -> str:
    """
    Suggest a title for the target note based on vault style.

    Args:
        target_note: The note needing a title
        sample_notes: Notes to sample title style from
        model: Anthropic model to use
        api_key: Anthropic API key

    Returns:
        LLM response with title suggestions
    """
    prompt_template = load_prompt("suggest_title")

    # Exclude target note and sample a reasonable number of titles
    samples = [n for n in sample_notes if n.path != target_note.path][:50]

    prompt = prompt_template.format(
        target_content=target_note.body,
        sample_titles=format_titles_for_prompt(samples),
    )

    logger.debug(f"Prompt length: {len(prompt)} chars")

    client = anthropic.Anthropic(api_key=api_key)

    message = client.messages.create(
        model=model,
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt}],
    )

    return message.content[0].text
