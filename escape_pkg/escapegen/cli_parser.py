import argparse
from escapegen.config import APP_NAME, APP_DESC

_ENCODE_MODES = ["escape", "unescape"]
_ENCODER_MODES = ["html", "xml", "json", "csv", "url"]


def _add_string_arg(p: argparse.ArgumentParser) -> None:
    p.add_argument(
        "-s",
        "--string",
        default=None,
        help="Input string to process. If omitted, reads from stdin.",
    )


def _add_strict_arg(p: argparse.ArgumentParser) -> None:
    p.add_argument(
        "--strict",
        action="store_true",
        default=False,
        help="Raise an error on unknown or invalid entities instead of ignoring them.",
    )


def _build_escape_subparser(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser("escape", help="Escape special characters in text")
    _add_string_arg(p)
    p.add_argument(
        "--encoder",
        choices=_ENCODER_MODES,
        default="html",
        help="Encoder to use (default: html)",
    )


def _build_unescape_subparser(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser("unescape", help="Unescape / decode entity references")
    _add_string_arg(p)
    _add_strict_arg(p)


def _build_decode_subparser(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser("decode", help="Decode HTML entity references")
    _add_string_arg(p)
    _add_strict_arg(p)


def _build_list_entities_subparser(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser("list-entities", help="List known HTML5 named entities")
    p.add_argument(
        "--filter",
        dest="name_filter",
        default="",
        help="Only list entities whose names contain this substring.",
    )


def parse_args(argv=None):
    """
    Parse CLI arguments.

    Supports an optional subcommand (escape / unescape / decode / list-entities).
    When no subcommand is present, the legacy flat ``--mode`` interface is used
    for backward compatibility.
    """
    top = argparse.ArgumentParser(prog=APP_NAME, description=APP_DESC, add_help=True)
    sub = top.add_subparsers(dest="command")

    _build_escape_subparser(sub)
    _build_unescape_subparser(sub)
    _build_decode_subparser(sub)
    _build_list_entities_subparser(sub)

    args, remainder = top.parse_known_args(argv)

    if args.command is None:
        flat = argparse.ArgumentParser(prog=APP_NAME, description=APP_DESC)
        flat.add_argument(
            "-m",
            "--mode",
            required=True,
            choices=_ENCODE_MODES,
            help="Operation mode: escape or unescape",
        )
        flat.add_argument(
            "-s",
            "--string",
            default=None,
            help="Input string to process. If not provided, reads from stdin.",
        )
        flat.add_argument("--strict", action="store_true", default=False)
        return flat.parse_args(argv)

    return args
