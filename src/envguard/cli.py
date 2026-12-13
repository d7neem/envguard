"""Command-line interface for envguard."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import List, Optional

from . import __version__
from .core import audit_env


def build_parser() -> argparse.ArgumentParser:
    """Create the argument parser for envguard."""
    parser = argparse.ArgumentParser(
        prog="envguard",
        description="Validate .env files against .env.example and catch common config issues.",
    )
    parser.add_argument(
        "--env",
        type=Path,
        default=Path(".env"),
        help="Path to the .env file (default: .env)",
    )
    parser.add_argument(
        "--example",
        type=Path,
        default=Path(".env.example"),
        help="Path to the .env.example file (default: .env.example)",
    )
    parser.add_argument(
        "--no-example",
        action="store_true",
        help="Skip comparison against .env.example",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Treat empty values as errors (exit code 1)",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    """Run the envguard CLI and return an exit code."""
    parser = build_parser()
    args = parser.parse_args(argv)

    example_path = None if args.no_example else args.example
    if example_path is not None and not example_path.exists():
        example_path = None

    try:
        result = audit_env(args.env, example_path)
    except FileNotFoundError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    if result.missing_keys:
        print("Missing keys (present in example, missing in .env):")
        for key in result.missing_keys:
            print(f"  - {key}")

    if result.duplicate_keys:
        print("Duplicate keys:")
        for key in result.duplicate_keys:
            print(f"  - {key}")

    if result.empty_keys:
        print("Empty values:")
        for key in result.empty_keys:
            print(f"  - {key}")

    if result.extra_keys:
        print("Extra keys (not in example):")
        for key in result.extra_keys:
            print(f"  - {key}")

    has_failure = result.has_errors or (args.strict and bool(result.empty_keys))
    if not any(
        [
            result.missing_keys,
            result.duplicate_keys,
            result.empty_keys,
            result.extra_keys,
        ]
    ):
        print("OK: .env looks good.")

    return 1 if has_failure else 0


if __name__ == "__main__":
    raise SystemExit(main())
