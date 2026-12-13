"""Core parser and validation logic for envguard."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional

LINE_PATTERN = re.compile(r"^(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)$")


@dataclass
class AuditResult:
    """Represents the result of auditing a .env file."""

    missing_keys: List[str] = field(default_factory=list)
    extra_keys: List[str] = field(default_factory=list)
    empty_keys: List[str] = field(default_factory=list)
    duplicate_keys: List[str] = field(default_factory=list)
    placeholder_keys: List[str] = field(default_factory=list)

    @property
    def has_errors(self) -> bool:
        """Return True if any blocking issues were found."""
        return bool(self.missing_keys or self.duplicate_keys)


def parse_env_file(path: Path) -> tuple[Dict[str, str], List[str]]:
    """Parse a .env file into a key-value dict and a list of duplicate keys."""
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    values: Dict[str, str] = {}
    duplicates: List[str] = []

    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue

        match = LINE_PATTERN.match(line)
        if not match:
            continue

        key, value = match.group(1), match.group(2).strip()
        if (value.startswith('"') and value.endswith('"')) or (
            value.startswith("'") and value.endswith("'")
        ):
            value = value[1:-1]

        if key in values and key not in duplicates:
            duplicates.append(key)
        values[key] = value

    return values, duplicates


PLACEHOLDER_VALUES = {"changeme", "todo", "your_api_key_here", "replace_me"}


def audit_env(
    env_path: Path,
    example_path: Optional[Path] = None,
) -> AuditResult:
    """Audit an env file, optionally comparing against an example file."""
    env_vars, duplicates = parse_env_file(env_path)
    result = AuditResult(duplicate_keys=sorted(duplicates))

    for key, value in sorted(env_vars.items()):
        if value == "":
            result.empty_keys.append(key)
        elif value.strip().lower() in PLACEHOLDER_VALUES:
            result.placeholder_keys.append(key)

    if example_path is not None:
        example_vars, _ = parse_env_file(example_path)
        result.missing_keys = sorted(set(example_vars) - set(env_vars))
        result.extra_keys = sorted(set(env_vars) - set(example_vars))

    return result
