class EscapeGenError(Exception):
    """Base exception class for escapegen package."""
    pass


class InvalidEntityError(EscapeGenError):
    """Raised when an HTML entity name is not recognised."""

    def __init__(self, message: str, name: str = "", position: int = -1) -> None:
        self.name = name
        self.position = position
        super().__init__(message)

    def __str__(self) -> str:
        parts = [self.args[0]]
        if self.name:
            parts.append(f"entity='{self.name}'")
        if self.position >= 0:
            parts.append(f"position={self.position}")
        return " ".join(parts)


class DecodingError(EscapeGenError):
    """Raised when decoding an entity or escape sequence fails."""

    def __init__(self, message: str, position: int = -1) -> None:
        self.position = position
        super().__init__(message)

    def __str__(self) -> str:
        if self.position >= 0:
            return f"{self.args[0]} (at position {self.position})"
        return self.args[0]


class EncodingError(EscapeGenError):
    """Raised when encoding a character or string fails."""

    def __init__(self, message: str, codepoint: int = -1, position: int = -1) -> None:
        self.codepoint = codepoint
        self.position = position
        super().__init__(message)

    def __str__(self) -> str:
        parts = [self.args[0]]
        if self.codepoint >= 0:
            parts.append(f"codepoint=U+{self.codepoint:04X}")
        if self.position >= 0:
            parts.append(f"position={self.position}")
        return " ".join(parts)
