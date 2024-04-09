"""Text scanner that splits input into plain-text and entity spans."""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Iterator, List

_ENTITY_PAT = re.compile(
    r"&(?:"
    r"[a-zA-Z][a-zA-Z0-9]*;?"
    r"|#[0-9]{1,7};"
    r"|#[xX][0-9a-fA-F]{1,6};"
    r")"
)


@dataclass(frozen=True)
class TextSpan:
    """A contiguous segment of an input string."""

    start: int
    end: int
    kind: str  # "text" | "entity" | "codepoint"
    text: str

    def __len__(self) -> int:
        return self.end - self.start

    def is_entity(self) -> bool:
        return self.kind in ("entity", "codepoint")

    def is_text(self) -> bool:
        return self.kind == "text"


def scan_text(text: str) -> List[TextSpan]:
    """
    Split *text* into a list of :class:`TextSpan` objects.

    Each span is labelled as one of:

    * ``"text"``      — a plain-text segment with no entity references.
    * ``"entity"``    — a named HTML entity reference (``&name;``).
    * ``"codepoint"`` — a numeric character reference (``&#N;`` or ``&#xN;``).
    """
    spans: List[TextSpan] = []
    cursor = 0

    for m in _ENTITY_PAT.finditer(text):
        start, end = m.start(), m.end()

        if cursor < start:
            spans.append(TextSpan(cursor, start, "text", text[cursor:start]))

        raw = m.group(0)
        if raw.startswith("&#"):
            kind = "codepoint"
        else:
            kind = "entity"

        spans.append(TextSpan(start, end, kind, raw))
        cursor = end

    if cursor < len(text):
        spans.append(TextSpan(cursor, len(text), "text", text[cursor:]))

    return spans


def iter_spans(text: str) -> Iterator[TextSpan]:
    """Yield :class:`TextSpan` objects one at a time (lazy version of :func:`scan_text`)."""
    yield from scan_text(text)


def extract_entities(text: str) -> List[str]:
    """Return a list of all entity reference strings found in *text*."""
    return [span.text for span in scan_text(text) if span.is_entity()]


def has_entities(text: str) -> bool:
    """Return *True* if *text* contains at least one entity reference."""
    return any(span.is_entity() for span in scan_text(text))


def plain_text(text: str) -> str:
    """Return only the non-entity portions of *text* concatenated together."""
    return "".join(span.text for span in scan_text(text) if span.is_text())
