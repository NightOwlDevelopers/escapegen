"""HTML entity decoder supporting named, decimal, and hex references."""
from __future__ import annotations

import re
from typing import Optional

from escapegen.entities import HTML5_ENTITIES
from escapegen.errors import DecodingError, InvalidEntityError

_UNICODE_REPLACEMENT = "\ufffd"

_ENTITY_RE = re.compile(
    r"&(?:"
    r"([a-zA-Z][a-zA-Z0-9]*);?"
    r"|#([0-9]{1,7});"
    r"|#[xX]([0-9a-fA-F]{1,6});"
    r")"
)

_SURROGATE_MIN = 0xD800
_SURROGATE_MAX = 0xDFFF
_MAX_CODEPOINT = 0x10FFFF


def decode_numeric(n: int, strict: bool = False) -> str:
    """
    Convert numeric codepoint *n* to a Unicode character.

    Surrogate pairs (U+D800–U+DFFF) and codepoints above U+10FFFF are invalid;
    when *strict* is *True* a :class:`~escapegen.errors.DecodingError` is
    raised, otherwise the Unicode replacement character U+FFFD is returned.
    """
    if _SURROGATE_MIN <= n <= _SURROGATE_MAX:
        if strict:
            raise DecodingError(
                f"Surrogate codepoint U+{n:04X} is not allowed in HTML"
            )
        return _UNICODE_REPLACEMENT
    if n > _MAX_CODEPOINT or n < 0:
        if strict:
            raise DecodingError(f"Codepoint {n} is out of the Unicode range")
        return _UNICODE_REPLACEMENT
    if n == 0:
        if strict:
            raise DecodingError("Null codepoint (U+0000) is not allowed")
        return _UNICODE_REPLACEMENT
    return chr(n)


def _replace_entity(m: re.Match, strict: bool = False) -> str:
    name, dec, hexval = m.group(1), m.group(2), m.group(3)

    if name is not None:
        char = HTML5_ENTITIES.get(name)
        if char is not None:
            return char
        if strict:
            raise InvalidEntityError(
                f"Unknown HTML5 entity: '&{name};'",
                name=name,
                position=m.start(),
            )
        return m.group(0)

    if dec is not None:
        return decode_numeric(int(dec, 10), strict=strict)

    if hexval is not None:
        return decode_numeric(int(hexval, 16), strict=strict)

    return m.group(0)


def decode_entities(text: str, strict: bool = False) -> str:
    """
    Decode all HTML entity references in *text*.

    Handles:

    * Named entities: ``&amp;`` ``&lt;`` ``&euro;`` etc.
    * Decimal numeric references: ``&#8364;``
    * Hex numeric references: ``&#x20AC;`` / ``&#X20AC;``

    Parameters
    ----------
    text:
        Input string potentially containing entity references.
    strict:
        When *True*, raise :class:`~escapegen.errors.InvalidEntityError` for
        unknown named entities and :class:`~escapegen.errors.DecodingError` for
        invalid codepoints.  When *False* (default) unknown entities and invalid
        codepoints are left as-is or replaced with U+FFFD respectively.
    """
    errors_encountered: list[Exception] = []

    def replacer(m: re.Match) -> str:
        try:
            return _replace_entity(m, strict=strict)
        except (InvalidEntityError, DecodingError) as exc:
            if strict:
                raise
            errors_encountered.append(exc)
            return m.group(0)

    return _ENTITY_RE.sub(replacer, text)


def is_entity_reference(text: str) -> bool:
    """Return *True* if *text* looks like a single entity reference."""
    return bool(_ENTITY_RE.fullmatch(text.strip()))
