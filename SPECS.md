# corpus CLI Specifications

## Overview

A CLI tool to enrich interconnected Markdown notes (Obsidian vault) by:
- Finding notes that could be linked but currently aren't
- Detecting duplicated/redundant information across notes
- Suggesting titles for new notes based on existing style

**Guiding principle**: Every suggestion must point to *where* in the text it applies. Knowledge is created when different pieces of information are linked meaningfully: that's how value is created.

## Input & Note Structure

- **Format**: Markdown files
- **Storage**: Obsidian vault
- **Fetching strategy**: Direct filesystem access (walk directory, parse files)
- **Internal links**: Wikilink style `[[note-name]]`
- **External links**: Markdown style (ignored by this tool)
- **Metadata**: YAML frontmatter with tags and properties (v1: optional, can be skipped)

## Commands

All commands operate on a **single note** for v1. Note is specified by path (relative or absolute).

### 1. `corpus find-links <note-path>`

Find notes that could be linked from the given note.

- **Input**: Path to a note (relative or absolute)
- **Process**: 
  - Fetch the target note content
  - Fetch all other notes in the vault
  - Filter by a specific tag
  - Send to LLM with formatted prompt asking for contextual link suggestions
  - Links should appear in-text where they enrich information (Wikipedia-style)
- **Output**: Inline suggestions pointing to specific locations in the text

Example output:
```
In the second paragraph, where you mention "distributed systems", consider linking to [[distributed-systems-intro]].
At the end of the text, "consensus algorithms" could link to [[raft-protocol]].
```

### 2. `corpus find-duplicates <note-path>`

Find redundant information across notes.

- **Input**: Path to a note
- **What counts as duplicate**:
  - Repeated ideas across notes
  - Notes that could be merged
  - Barely sketched ideas in one note that are expanded in another (→ link suggestion)
- **Output**: Highlight duplications with specific locations, suggest merging when appropriate

### 3. `corpus suggest-title <note-path>`

Suggest a title for a note based on its content.

- **Input**: Path to a note
- **Process**:
  - Analyze content of the target note
  - Sample existing notes to infer title style
  - LLM call to generate title following that style
- **Output**: Suggested title(s)

## Common Flags

- `--model <model>`: Override the default LLM model (e.g., `--model claude-sonnet-4-20250514`)
- `--debug`: Enable debug-level logging

## Technical Decisions

### LLM Integration

- **Provider**: Anthropic API (direct)
- All three features rely on LLM calls
- Prompt formatting: structured prompts with note content
- Context strategy (v1): Send all notes to LLM (future: RAG-based filtering)

### Note Fetching

- Direct filesystem access
- Walk the vault directory, parse markdown files
- Exclude directories/files as configured
- Future: tag/property filtering by parsing YAML frontmatter

### Configuration

**Config file**: `corpus.toml`

Location precedence:
1. Vault root (if running from within vault)
2. `~/.config/corpus/corpus.toml`

Example `corpus.toml`:
```toml
vault = "/path/to/obsidian/vault"
model = "claude-sonnet-4-20250514"

exclude = [
  ".obsidian",
  "attachments",
  "templates",
]
```

**API keys**: `.env` file (git-ignored)
- `ANTHROPIC_API_KEY`

### Error Handling & Logging

- **Error handling**: Verbose error messages, but don't wrap everything in try/except. Add handling as errors are encountered.
- **Logging**: Python `logging` module with debug and info levels
- **Debug flag**: `--debug` to enable debug-level logging

## Future Considerations (out of scope for v1)

- RAG-based context filtering for large vaults
- Formatted/parseable output (JSON, etc.)
- Automatic link insertion with confirmation
- Batch mode: `--all`, `--tag "sometag"`
- Tag/property filtering when fetching notes
- OpenRouter integration for multi-provider support
- Obsidian Local REST API integration
