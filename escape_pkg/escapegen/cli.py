import sys

from escapegen.cli_parser import parse_args
from escapegen.entities import all_entity_names, HTML5_ENTITIES
from escapegen.errors import EscapeGenError
from escapegen.escaper import process_string
from escapegen.utils import format_output


# ---------------------------------------------------------------------------
# Subcommand handlers
# ---------------------------------------------------------------------------

def _read_input(args) -> str:
    if args.string is not None:
        return args.string
    try:
        return sys.stdin.read()
    except Exception as exc:
        raise EscapeGenError(f"Read failure from stdin: {exc}") from exc


def _run_legacy(args) -> int:
    """Handle the legacy flat --mode interface."""
    input_str = _read_input(args)
    result = process_string(input_str, args.mode)
    sys.stdout.write(format_output(result))
    return 0


def _run_escape(args) -> int:
    from escapegen.encoders import get_encoder
    input_str = _read_input(args)
    encoder_mode = getattr(args, "encoder", "html")
    enc = get_encoder(encoder_mode)
    sys.stdout.write(format_output(enc.encode(input_str)))
    return 0


def _run_unescape(args) -> int:
    input_str = _read_input(args)
    strict = getattr(args, "strict", False)
    result = process_string(input_str, "unescape")
    sys.stdout.write(format_output(result))
    return 0


def _run_decode(args) -> int:
    from escapegen.decoder import decode_entities
    input_str = _read_input(args)
    strict = getattr(args, "strict", False)
    try:
        result = decode_entities(input_str, strict=strict)
    except EscapeGenError as exc:
        raise
    sys.stdout.write(format_output(result))
    return 0


def _run_list_entities(args) -> int:
    name_filter = getattr(args, "name_filter", "").lower()
    names = all_entity_names()
    if name_filter:
        names = [n for n in names if name_filter in n.lower()]
    for name in names:
        char = HTML5_ENTITIES[name]
        cp = ord(char) if len(char) == 1 else -1
        cp_str = f"U+{cp:04X}" if cp >= 0 else "multi"
        sys.stdout.write(f"&{name}; = {repr(char)} ({cp_str})\n")
    return 0


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main():
    try:
        args = parse_args()
        command = getattr(args, "command", None)

        if command == "escape":
            rc = _run_escape(args)
        elif command == "unescape":
            rc = _run_unescape(args)
        elif command == "decode":
            rc = _run_decode(args)
        elif command == "list-entities":
            rc = _run_list_entities(args)
        else:
            rc = _run_legacy(args)

        sys.exit(rc)

    except EscapeGenError as exc:
        sys.stderr.write(f"escapegen: error: {exc}\n")
        sys.exit(1)
    except Exception as exc:
        sys.stderr.write(f"escapegen: error: {exc}\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
