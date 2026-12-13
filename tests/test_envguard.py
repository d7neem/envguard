"""Unit tests for envguard."""

import tempfile
import unittest
from pathlib import Path

from envguard.cli import main
from envguard.core import audit_env, parse_env_file


class TestEnvGuard(unittest.TestCase):
    """Test suite for envguard core and CLI."""

    def test_parse_env_file_handles_quotes_and_duplicates(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            env_path = Path(tmp) / ".env"
            env_path.write_text(
                '# comment\nAPI_KEY="secret"\nPORT=8080\nPORT=9090\n',
                encoding="utf-8",
            )
            values, duplicates = parse_env_file(env_path)
            self.assertEqual(values["API_KEY"], "secret")
            self.assertEqual(values["PORT"], "9090")
            self.assertEqual(duplicates, ["PORT"])

    def test_audit_env_detects_missing_extra_and_empty(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            env_path = Path(tmp) / ".env"
            example_path = Path(tmp) / ".env.example"
            env_path.write_text("DB_URL=\nEXTRA_FLAG=1\n", encoding="utf-8")
            example_path.write_text("DB_URL=\nAPI_KEY=\n", encoding="utf-8")

            result = audit_env(env_path, example_path)
            self.assertEqual(result.missing_keys, ["API_KEY"])
            self.assertEqual(result.extra_keys, ["EXTRA_FLAG"])
            self.assertEqual(result.empty_keys, ["DB_URL"])
            self.assertTrue(result.has_errors)

    def test_cli_returns_zero_when_valid(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            env_path = Path(tmp) / ".env"
            example_path = Path(tmp) / ".env.example"
            env_path.write_text("APP_ENV=prod\n", encoding="utf-8")
            example_path.write_text("APP_ENV=dev\n", encoding="utf-8")

            code = main(["--env", str(env_path), "--example", str(example_path)])
            self.assertEqual(code, 0)

    def test_placeholder_detection_and_json_output(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            env_path = Path(tmp) / ".env"
            env_path.write_text("API_KEY=changeme\n", encoding="utf-8")

            result = audit_env(env_path)
            self.assertEqual(result.placeholder_keys, ["API_KEY"])

            code = main(["--env", str(env_path), "--no-example", "--json"])
            self.assertEqual(code, 0)


if __name__ == "__main__":
    unittest.main()
