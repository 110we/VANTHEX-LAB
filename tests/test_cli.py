from __future__ import annotations

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from vanthex_lab.cli import main


class CliTests(unittest.TestCase):
    def test_cli_prints_valid_json_report(self) -> None:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = main(["--hosts", "6", "--steps", "4", "--seed", "1"])
        self.assertEqual(code, 0)
        data = json.loads(buf.getvalue())
        self.assertIn("summary", data)

    def test_cli_writes_report_creating_parent_dirs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_path = Path(tmp) / "nested" / "report.json"
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                code = main(["--hosts", "5", "--steps", "3", "--report", str(out_path)])
            self.assertEqual(code, 0)
            self.assertTrue(out_path.is_file())
            data = json.loads(out_path.read_text(encoding="utf-8"))
            self.assertIn("summary", data)

    def test_cli_invalid_config_returns_exit_code_2(self) -> None:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = main(["--spread", "1.5"])
        self.assertEqual(code, 2)
        self.assertIn("configuration error", buf.getvalue())

    def test_cli_preset_high_runs_cleanly(self) -> None:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = main(["--preset", "high", "--seed", "42"])
        self.assertEqual(code, 0)
        data = json.loads(buf.getvalue())
        self.assertEqual(data["config"]["host_count"], 24)


if __name__ == "__main__":
    unittest.main()
