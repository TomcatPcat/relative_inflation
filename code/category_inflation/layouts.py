"""Parse official SHS layout and reading-card files."""

from __future__ import annotations

import re
from pathlib import Path

_LAYOUT_LINE = re.compile(
    r"@\s*(\d+)\s+([A-Za-z][A-Za-z0-9_]*)\s+(\$)?\s*(\d+)(?:\.(\d+))?",
)


def parse_layout(path: Path) -> dict[str, tuple[int, int, bool]]:
    """Return variable -> (start_1indexed, width, is_character)."""
    text = Path(path).read_text(encoding="latin-1")
    specs: dict[str, tuple[int, int, bool]] = {}
    for match in _LAYOUT_LINE.finditer(text):
        start = int(match.group(1))
        name = match.group(2).upper()
        is_char = match.group(3) == "$"
        width = int(match.group(4))
        specs[name] = (start, width, is_char)
    if not specs:
        raise ValueError(f"No layout fields parsed from {path}")
    return specs


def colspecs_for(specs: dict[str, tuple[int, int, bool]], names: list[str]) -> tuple[list[str], list[tuple[int, int]]]:
    missing = [name for name in names if name.upper() not in specs]
    if missing:
        raise KeyError(f"Layout is missing variables: {missing}")
    ordered = [name.upper() for name in names]
    colspecs = []
    for name in ordered:
        start, width, _is_char = specs[name]
        colspecs.append((start - 1, start - 1 + width))
    return ordered, colspecs
