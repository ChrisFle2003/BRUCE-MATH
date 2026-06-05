import unittest

from bruce.cli.args import build_parser, normalize_cli_argv, validate_mode_conflicts


class TestCLIArgsHelpers(unittest.TestCase):
    def test_normalize_cli_argv_keeps_negative_sequence_values(self) -> None:
        argv = ["--sequence", "-5,-10,-15"]
        normalized = normalize_cli_argv(argv)
        self.assertEqual(normalized, ["--sequence=-5,-10,-15"])

    def test_normalize_cli_argv_keeps_negative_simplify_values(self) -> None:
        argv = ["--simplify", "-x + 0"]
        normalized = normalize_cli_argv(argv)
        self.assertEqual(normalized, ["--simplify=-x + 0"])

    def test_validate_mode_conflicts_raises_for_invalid_combo(self) -> None:
        parser = build_parser("de")
        args = parser.parse_args(["--sequence", "1,2,3", "--goal-search"])

        with self.assertRaises(SystemExit):
            validate_mode_conflicts(args, parser, "de")


if __name__ == "__main__":
    unittest.main()
