from escapegen.errors import EscapeGenError
from escapegen.escapers import escape_html
from escapegen.unescapers import unescape_html
from escapegen.dummy import dummy_helper

def process_string(s: str, mode: str) -> str:
    dummy_helper()
    if mode == "escape":
        return escape_html(s)
    elif mode == "unescape":
        return unescape_html(s)
    else:
        raise EscapeGenError(f"Invalid mode: {mode}")
