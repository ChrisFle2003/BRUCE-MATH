import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory

from bruce.cli.modes import main


class TestCLIModesDirect(unittest.TestCase):
    def test_main_version_output_direct(self) -> None:
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            rc = main(["--version"])

        self.assertEqual(rc, 0)
        rendered = stdout.getvalue()
        self.assertIn("BRUCE-CORE Version: 0.1.0", rendered)
        self.assertIn("Unterstuetzte Sprachen: de,en", rendered)

    def test_main_list_traces_conflict_direct(self) -> None:
        stderr = io.StringIO()
        with redirect_stderr(stderr):
            with self.assertRaises(SystemExit) as ctx:
                main(["Was ist 1 plus 1?", "--list-traces"])

        self.assertEqual(ctx.exception.code, 2)
        self.assertIn("Nutze --list-traces ohne query", stderr.getvalue())

    def test_main_simplify_query_shorthand_json_direct(self) -> None:
        with TemporaryDirectory() as tmp:
            stdout = io.StringIO()
            with redirect_stdout(stdout):
                rc = main(["x + 0", "--simplify", "--output-format", "json", "--trace-root", str(Path(tmp) / "traces")])

            self.assertEqual(rc, 0)
            payload = json.loads(stdout.getvalue())
            self.assertEqual(payload["status"], "simplified")
            self.assertEqual(payload["after"], "x")
            self.assertIn("trace_meta", payload)

    def test_main_simplify_negative_expression_direct(self) -> None:
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            rc = main(["--simplify", "-x + 0", "--output-format", "json"])

        self.assertEqual(rc, 0)
        payload = json.loads(stdout.getvalue())
        self.assertIn(payload["status"], {"invalid_input", "unchanged", "simplified"})


if __name__ == "__main__":
    unittest.main()
