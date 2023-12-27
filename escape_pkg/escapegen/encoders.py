"""Multiple encoding strategies for text containing special characters."""
from __future__ import annotations

import urllib.parse
from abc import ABC, abstractmethod
from typing import Optional

from escapegen.entities import HTML5_ENTITIES, codepoint_to_names


class Encoder(ABC):
    """Abstract base class for text encoders/decoders."""

    @abstractmethod
    def encode(self, text: str) -> str:
        """Encode *text*, escaping special characters."""

    @abstractmethod
    def decode(self, text: str) -> str:
        """Decode *text*, reversing the encoding applied by :meth:`encode`."""

    def round_trip(self, text: str) -> str:
        """Encode and immediately decode *text* (useful for testing)."""
        return self.decode(self.encode(text))


class HtmlEncoder(Encoder):
    """
    HTML encoder that uses named entities where available and falls back
    to decimal numeric character references (``&#N;``) for everything else.

    The five mandatory XML/HTML entities (``& < > " '``) are always encoded.
    Additional characters outside the ASCII printable range are also encoded.
    """

    # Map from character → preferred named entity
    _CHAR_TO_ENTITY = {v: k for k, v in HTML5_ENTITIES.items() if len(v) == 1}

    def encode(self, text: str) -> str:
        result: list[str] = []
        for ch in text:
            cp = ord(ch)
            if ch in ("&", "<", ">", '"', "'"):
                names = codepoint_to_names(cp)
                result.append(f"&{names[0]};" if names else f"&#{cp};")
            elif cp > 127:
                names = codepoint_to_names(cp)
                result.append(f"&{names[0]};" if names else f"&#{cp};")
            else:
                result.append(ch)
        return "".join(result)

    def decode(self, text: str) -> str:
        import html
        return html.unescape(text)


class XmlEncoder(Encoder):
    """
    XML encoder that replaces only the five mandatory XML entities:
    ``& < > " '``.
    """

    _XML_MAP = {
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&apos;",
    }
    _XML_REVERSE = {v: k for k, v in _XML_MAP.items()}

    def encode(self, text: str) -> str:
        result: list[str] = []
        for ch in text:
            result.append(self._XML_MAP.get(ch, ch))
        return "".join(result)

    def decode(self, text: str) -> str:
        for entity, char in self._XML_REVERSE.items():
            text = text.replace(entity, char)
        return text


class JsonEncoder(Encoder):
    """
    JSON-style backslash encoder for control characters and non-ASCII.

    Encodes: ``\\n \\r \\t \\b \\f \\\\ \\"``.
    Non-ASCII code points above U+007F become ``\\uXXXX`` escapes.
    """

    _ESCAPE_MAP = {
        "\n": "\\n",
        "\r": "\\r",
        "\t": "\\t",
        "\b": "\\b",
        "\f": "\\f",
        "\\": "\\\\",
        '"': '\\"',
    }

    def encode(self, text: str) -> str:
        result: list[str] = []
        for ch in text:
            if ch in self._ESCAPE_MAP:
                result.append(self._ESCAPE_MAP[ch])
            elif ord(ch) > 127:
                result.append(f"\\u{ord(ch):04x}")
            else:
                result.append(ch)
        return "".join(result)

    def decode(self, text: str) -> str:
        import json
        try:
            return json.loads(f'"{text}"')
        except json.JSONDecodeError:
            return text


class CsvEncoder(Encoder):
    """
    CSV encoder: doubles internal double-quotes and wraps the field in
    double-quotes if it contains a comma, double-quote, or newline.
    """

    def encode(self, text: str) -> str:
        if '"' in text or "," in text or "\n" in text or "\r" in text:
            return '"' + text.replace('"', '""') + '"'
        return text

    def decode(self, text: str) -> str:
        if text.startswith('"') and text.endswith('"'):
            inner = text[1:-1]
            return inner.replace('""', '"')
        return text


class UrlEncoder(Encoder):
    """
    URL percent-encoder (application/x-www-form-urlencoded style).

    Spaces are encoded as ``%20`` (not ``+``).
    """

    def encode(self, text: str) -> str:
        return urllib.parse.quote(text, safe="")

    def decode(self, text: str) -> str:
        return urllib.parse.unquote(text)


def get_encoder(mode: str) -> Encoder:
    """
    Return an :class:`Encoder` instance for *mode*.

    Supported modes: ``"html"``, ``"xml"``, ``"json"``, ``"csv"``, ``"url"``.
    Raises :class:`KeyError` for unknown modes.
    """
    _registry = {
        "html": HtmlEncoder,
        "xml": XmlEncoder,
        "json": JsonEncoder,
        "csv": CsvEncoder,
        "url": UrlEncoder,
    }
    cls = _registry.get(mode.lower())
    if cls is None:
        raise KeyError(f"Unknown encoder mode: '{mode}'")
    return cls()
