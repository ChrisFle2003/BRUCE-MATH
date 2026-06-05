import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil
import json

from bruce.core import BruceCore, process_query


class TestBruceMVP(unittest.TestCase):
    def test_modular_components_importable(self) -> None:
        import bruce.calculator as calculator
        import bruce.language as language
        import bruce.module_loader as module_loader
        import bruce.safety as safety
        import bruce.template_engine as template_engine
        import bruce.trace_logger as trace_logger
        import bruce.verifier as verifier

        self.assertTrue(hasattr(calculator, "evaluate_expression_no_eval"))
        self.assertTrue(hasattr(language, "detect_language"))
        self.assertTrue(hasattr(module_loader, "resolve_module"))
        self.assertTrue(hasattr(safety, "apply_safe_shutdown"))
        self.assertTrue(hasattr(template_engine, "render_template"))
        self.assertTrue(hasattr(trace_logger, "persist_trace_append_only"))
        self.assertTrue(hasattr(verifier, "verify_result"))

    def test_brucecore_is_still_main_interface(self) -> None:
        core = BruceCore()
        result = core.process("Was ist 2 plus 2?")
        self.assertEqual(result.output, "2 plus 2 ergibt 4.")
        self.assertEqual(result.trace["status"], "success")

    def test_multiplication_golden_case(self) -> None:
        result = process_query("Was ist 17 mal 38?")
        self.assertEqual(result["output"], "17 mal 38 ergibt 646.")

        trace = result["trace"]
        self.assertEqual(trace["status"], "success")
        self.assertEqual(trace["subject"]["detected"], "math")
        self.assertEqual(trace["intent"]["detected"], "calculate")
        self.assertEqual(trace["module"]["id"], "MATH.ARITH.MULTIPLICATION.001")
        self.assertEqual(trace["module"]["version"], "1.0.0")
        self.assertEqual(trace["template"]["id"], "TPL.MATH.MULTIPLICATION.BASIC.001")
        self.assertEqual(trace["template"]["version"], "1.0.0")
        self.assertEqual(trace["formula"]["id"], "MATH.ARITH.MULTIPLICATION.FORMULA.001")
        self.assertEqual(trace["formula"]["version"], "1.0.0")
        self.assertEqual(trace["tool_call"]["result"], 646)

    def test_unknown_input_safe_shutdown(self) -> None:
        result = process_query("Erzaehl mir was ueber Sterne.")
        self.assertEqual(result["trace"]["status"], "safe_shutdown")
        self.assertIn("nicht sicher beantworten", result["output"])
        self.assertEqual(result["trace"]["error_code"], "SUBJECT_UNKNOWN")
        self.assertEqual(result["trace"]["error"]["code"], "SUBJECT_UNKNOWN")
        self.assertIn("Fachbereich", result["trace"]["error"]["message"])
        self.assertEqual(result["trace"]["failed_at"], "subject_detection")
        self.assertEqual(result["trace"]["safe_shutdown_reason"], "SUBJECT_UNKNOWN")

    def test_trace_id_has_timestamp_and_suffix(self) -> None:
        result = process_query("Was ist 1 plus 1?")
        trace_id = result["trace"]["trace_id"]
        self.assertRegex(trace_id, r"^TRACE-\d{20}-[0-9a-f]{6}$")

    def test_trace_ids_unique_for_fast_runs(self) -> None:
        core = BruceCore()
        trace_ids = [core.process("Was ist 1 plus 1?").trace["trace_id"] for _ in range(50)]
        self.assertEqual(len(trace_ids), len(set(trace_ids)))

    def test_variant_with_star_operator(self) -> None:
        result = process_query("17*38")
        self.assertEqual(result["output"], "17 mal 38 ergibt 646.")
        self.assertEqual(result["trace"]["status"], "success")

    def test_variant_multipliziere_mit(self) -> None:
        result = process_query("Multipliziere 17 mit 38.")
        self.assertEqual(result["output"], "17 mal 38 ergibt 646.")
        self.assertEqual(result["trace"]["status"], "success")

    def test_addition_golden_case(self) -> None:
        result = process_query("Was ist 17 plus 38?")
        self.assertEqual(result["output"], "17 plus 38 ergibt 55.")
        self.assertEqual(result["trace"]["status"], "success")
        self.assertEqual(result["trace"]["module"]["id"], "MATH.ARITH.ADDITION.001")
        self.assertEqual(result["trace"]["tool_call"]["operation"], "add")

    def test_english_multiplication_output(self) -> None:
        result = process_query("What is 17 times 38?")
        self.assertEqual(result["output"], "17 times 38 equals 646.")
        self.assertEqual(result["trace"]["status"], "success")
        self.assertEqual(result["trace"]["language"]["detected"], "en")

    def test_english_expression_output(self) -> None:
        result = process_query("What is (2 + 3) * 4?")
        self.assertEqual(result["output"], "(2 + 3) * 4 equals 20.")
        self.assertEqual(result["trace"]["status"], "success")
        self.assertEqual(result["trace"]["language"]["detected"], "en")

    def test_variant_addiere_mit(self) -> None:
        result = process_query("Addiere 3 mit 9.")
        self.assertEqual(result["output"], "3 plus 9 ergibt 12.")
        self.assertEqual(result["trace"]["status"], "success")

    def test_subtraction_golden_case(self) -> None:
        result = process_query("Was ist 17 minus 8?")
        self.assertEqual(result["output"], "17 minus 8 ergibt 9.")
        self.assertEqual(result["trace"]["status"], "success")
        self.assertEqual(result["trace"]["module"]["id"], "MATH.ARITH.SUBTRACTION.001")
        self.assertEqual(result["trace"]["tool_call"]["operation"], "subtract")

    def test_division_golden_case(self) -> None:
        result = process_query("Was ist 21 geteilt durch 3?")
        self.assertEqual(result["output"], "21 geteilt durch 3 ergibt 7.")
        self.assertEqual(result["trace"]["status"], "success")
        self.assertEqual(result["trace"]["module"]["id"], "MATH.ARITH.DIVISION.001")
        self.assertEqual(result["trace"]["tool_call"]["operation"], "divide")

    def test_division_by_zero_safe_shutdown(self) -> None:
        result = process_query("Was ist 17 geteilt durch 0?")
        self.assertEqual(result["trace"]["status"], "safe_shutdown")
        self.assertEqual(result["trace"]["error"]["code"], "DIVISION_BY_ZERO")

    def test_division_by_zero_safe_shutdown_en(self) -> None:
        result = process_query("What is 17 divided by 0?")
        self.assertEqual(result["trace"]["status"], "safe_shutdown")
        self.assertEqual(result["trace"]["error"]["code"], "DIVISION_BY_ZERO")
        self.assertEqual(result["trace"]["error"]["message"], "Division by zero is not allowed.")
        self.assertIn("I cannot answer this input safely", result["output"])

    def test_expression_parentheses_golden_case(self) -> None:
        result = process_query("Was ist (2 + 3) * 4?")
        self.assertEqual(result["output"], "(2 + 3) * 4 ergibt 20.")
        self.assertEqual(result["trace"]["status"], "success")
        self.assertEqual(result["trace"]["module"]["id"], "MATH.ARITH.EXPRESSION.001")
        self.assertEqual(result["trace"]["tool_call"]["operation"], "expression_eval")

    def test_expression_precedence(self) -> None:
        result = process_query("Was ist 2 + 3 * 4?")
        self.assertEqual(result["output"], "2 + 3 * 4 ergibt 14.")
        self.assertEqual(result["trace"]["status"], "success")

    def test_expression_with_words(self) -> None:
        result = process_query("Was ist 2 plus 3 mal 4?")
        self.assertEqual(result["output"], "2 + 3 * 4 ergibt 14.")
        self.assertEqual(result["trace"]["status"], "success")

    def test_expression_unary_minus(self) -> None:
        result = process_query("Was ist -3 + 5?")
        self.assertEqual(result["output"], "-3 plus 5 ergibt 2.")
        self.assertEqual(result["trace"]["status"], "success")

    def test_expression_unary_minus_after_multiply(self) -> None:
        result = process_query("Was ist 5 * -2?")
        self.assertEqual(result["output"], "5 mal -2 ergibt -10.")
        self.assertEqual(result["trace"]["status"], "success")

    def test_expression_unary_minus_before_parentheses(self) -> None:
        result = process_query("Was ist -(2 + 3)?")
        self.assertEqual(result["output"], "-(2 + 3) ergibt -5.")
        self.assertEqual(result["trace"]["status"], "success")

    def test_expression_unary_plus_before_parentheses(self) -> None:
        result = process_query("Was ist +(2 + 3) * 4?")
        self.assertEqual(result["output"], "+(2 + 3) * 4 ergibt 20.")
        self.assertEqual(result["trace"]["status"], "success")

    def test_decimal_addition_comma(self) -> None:
        result = process_query("Was ist 2,5 plus 1,25?")
        self.assertEqual(result["output"], "2,5 plus 1,25 ergibt 3.75.")
        self.assertEqual(result["trace"]["status"], "success")
        self.assertEqual(result["trace"]["raw_slots"], {"a": "2,5", "b": "1,25"})
        self.assertEqual(result["trace"]["slots"], {"a": 2.5, "b": 1.25})
        self.assertEqual(result["trace"]["result"], 3.75)
        self.assertEqual(result["trace"]["verification"]["status"], "ok")

    def test_decimal_output_comma_style(self) -> None:
        result = process_query("Was ist 2,5 plus 1,25?", decimal_style="comma")
        self.assertEqual(result["output"], "2,5 plus 1,25 ergibt 3,75.")
        self.assertEqual(result["trace"]["status"], "success")

    def test_decimal_output_auto_style_de(self) -> None:
        result = process_query("Was ist 2,5 plus 1,25?", decimal_style="auto")
        self.assertEqual(result["output"], "2,5 plus 1,25 ergibt 3,75.")
        self.assertEqual(result["trace"]["status"], "success")

    def test_decimal_output_auto_style_en(self) -> None:
        result = process_query("What is 2.5 plus 1.25?", decimal_style="auto")
        self.assertEqual(result["output"], "2.5 plus 1.25 equals 3.75.")
        self.assertEqual(result["trace"]["status"], "success")

    def test_scientific_notation_expression_en(self) -> None:
        result = process_query("What is 1e-3 + 2?")
        self.assertEqual(result["output"], "1e-3 plus 2 equals 2.001.")
        self.assertEqual(result["trace"]["status"], "success")

    def test_scientific_notation_uppercase_e_en(self) -> None:
        result = process_query("What is 1E-3 + 2?")
        self.assertEqual(result["output"], "1e-3 plus 2 equals 2.001.")
        self.assertEqual(result["trace"]["status"], "success")

    def test_leading_decimal_point_en(self) -> None:
        result = process_query("What is .5 + .25?")
        self.assertEqual(result["output"], ".5 plus .25 equals 0.75.")
        self.assertEqual(result["trace"]["status"], "success")

    def test_invalid_decimal_style_raises(self) -> None:
        with self.assertRaises(ValueError):
            BruceCore(decimal_style="invalid")

    def test_expression_invalid_safe_shutdown(self) -> None:
        result = process_query("Was ist (2 + 3 * 4?")
        self.assertEqual(result["trace"]["status"], "safe_shutdown")
        self.assertEqual(result["trace"]["error"]["code"], "EXPRESSION_INVALID")
        self.assertEqual(result["trace"]["failed_at"], "expression_evaluation")
        self.assertEqual(result["trace"]["safe_shutdown_reason"], "EXPRESSION_INVALID")

    def test_language_marker_calculate_detects_english(self) -> None:
        detected = BruceCore._detect_language("Please calculate this")
        self.assertEqual(detected["detected"], "en")

    def test_language_marker_berechne_detects_german(self) -> None:
        detected = BruceCore._detect_language("Bitte berechne das")
        self.assertEqual(detected["detected"], "de")

    def test_missing_formula_version_safe_shutdown(self) -> None:
        with TemporaryDirectory() as tmp:
            repo_root = Path(tmp)
            _copy_fixture_tree(repo_root)
            (repo_root / "modules/math/formulas/multiplication.formula.1.0.0.json").unlink()

            result = BruceCore(repo_root=repo_root).process("Was ist 17 mal 38?")
            self.assertEqual(result.trace["status"], "safe_shutdown")
            self.assertEqual(result.trace["error_code"], "FORMULA_VERSION_MISSING")

    def test_missing_template_safe_shutdown(self) -> None:
        with TemporaryDirectory() as tmp:
            repo_root = Path(tmp)
            _copy_fixture_tree(repo_root)
            (repo_root / "modules/math/templates/multiplication.basic.1.0.0.json").unlink()

            result = BruceCore(repo_root=repo_root).process("Was ist 17 mal 38?")
            self.assertEqual(result.trace["status"], "safe_shutdown")
            self.assertEqual(result.trace["error_code"], "TEMPLATE_NOT_FOUND")

    def test_module_resolver_is_not_filename_hardcoded(self) -> None:
        with TemporaryDirectory() as tmp:
            repo_root = Path(tmp)
            _copy_fixture_tree(repo_root)
            original = repo_root / "modules/math/multiplication.json"
            renamed = repo_root / "modules/math/multiplication.altname.json"
            original.rename(renamed)

            result = BruceCore(repo_root=repo_root).process("Was ist 17 mal 38?")
            self.assertEqual(result.trace["status"], "success")
            self.assertEqual(result.output, "17 mal 38 ergibt 646.")

    def test_trace_persist_append_only(self) -> None:
        with TemporaryDirectory() as tmp:
            repo_root = Path(tmp)
            _copy_fixture_tree(repo_root)
            core = BruceCore(repo_root=repo_root)
            processed = core.process("Was ist 17 mal 38?")

            traces_root = repo_root / "traces"
            first = core.persist_trace_append_only(processed.trace, trace_root=traces_root)
            second = core.persist_trace_append_only(processed.trace, trace_root=traces_root)

            self.assertTrue(first.exists())
            self.assertTrue(second.exists())
            self.assertNotEqual(first, second)

            first_data = json.loads(first.read_text(encoding="utf-8"))
            second_data = json.loads(second.read_text(encoding="utf-8"))
            self.assertEqual(first_data["trace_id"], processed.trace["trace_id"])
            self.assertEqual(second_data["trace_id"], processed.trace["trace_id"])

            index_path = traces_root / "index.jsonl"
            self.assertTrue(index_path.exists())
            lines = index_path.read_text(encoding="utf-8").strip().splitlines()
            self.assertEqual(len(lines), 2)
            first_record = json.loads(lines[0])
            second_record = json.loads(lines[1])
            self.assertEqual(first_record["trace_id"], processed.trace["trace_id"])
            self.assertEqual(second_record["trace_id"], processed.trace["trace_id"])
            self.assertEqual(first_record["status"], "success")
            self.assertTrue(first_record["path"].endswith(".json"))

    def test_module_priority_selection(self) -> None:
        with TemporaryDirectory() as tmp:
            repo_root = Path(tmp)
            _copy_fixture_tree(repo_root)

            alt_template_path = repo_root / "modules/math/templates/multiplication.priority.1.0.0.json"
            alt_template = {
                "template_id": "TPL.MATH.MULTIPLICATION.PRIORITY.001",
                "version": "1.0.0",
                "language": "de",
                "subject": "math",
                "topic": "multiplication",
                "slots": ["a", "b", "result"],
                "text": "Prioritaet: {a} x {b} = {result}.",
                "status": "active",
            }
            alt_template_path.write_text(json.dumps(alt_template, ensure_ascii=False, indent=2), encoding="utf-8")

            alt_module_path = repo_root / "modules/math/multiplication.priority.json"
            alt_module = {
                "id": "MATH.ARITH.MULTIPLICATION.010",
                "version": "1.0.0",
                "subject": "math",
                "topic": "multiplication",
                "language": "de",
                "hierarchy_id": "school.math.arithmetic.multiplication",
                "patterns": ["mal", "*", "multipliziere"],
                "slots": ["a", "b"],
                "operation": "multiply",
                "tool_required": "calculator",
                "template_id": "TPL.MATH.MULTIPLICATION.PRIORITY.001",
                "formula_id": "MATH.ARITH.MULTIPLICATION.FORMULA.001",
                "formula_version": "1.0.0",
                "status": "active",
                "verification": "exact",
                "priority": 10,
            }
            alt_module_path.write_text(json.dumps(alt_module, ensure_ascii=False, indent=2), encoding="utf-8")

            result = BruceCore(repo_root=repo_root).process("Was ist 17 mal 38?")
            self.assertEqual(result.trace["status"], "success")
            self.assertEqual(result.trace["module"]["id"], "MATH.ARITH.MULTIPLICATION.010")
            self.assertEqual(result.output, "Prioritaet: 17 x 38 = 646.")

    def test_lookup_trace_by_id_via_index(self) -> None:
        with TemporaryDirectory() as tmp:
            repo_root = Path(tmp)
            _copy_fixture_tree(repo_root)
            core = BruceCore(repo_root=repo_root)
            processed = core.process("Was ist 17 mal 38?")

            traces_root = repo_root / "traces"
            core.persist_trace_append_only(processed.trace, trace_root=traces_root)

            found = core.lookup_trace_by_id(processed.trace["trace_id"], trace_root=traces_root)
            self.assertIsNotNone(found)
            assert found is not None
            self.assertEqual(found["trace_id"], processed.trace["trace_id"])
            self.assertEqual(found["status"], "success")

    def test_lookup_trace_by_id_for_multiple_fast_runs(self) -> None:
        with TemporaryDirectory() as tmp:
            repo_root = Path(tmp)
            _copy_fixture_tree(repo_root)
            core = BruceCore(repo_root=repo_root)
            traces_root = repo_root / "traces"

            trace_ids: list[str] = []
            for _ in range(8):
                processed = core.process("Was ist 6 mal 7?")
                trace_ids.append(processed.trace["trace_id"])
                core.persist_trace_append_only(processed.trace, trace_root=traces_root)

            self.assertEqual(len(trace_ids), len(set(trace_ids)))
            for trace_id in trace_ids:
                found = core.lookup_trace_by_id(trace_id, trace_root=traces_root)
                self.assertIsNotNone(found)
                assert found is not None
                self.assertEqual(found["trace_id"], trace_id)
                self.assertEqual(found.get("tool_call", {}).get("result"), 42)

    def test_lookup_trace_by_id_fallback_without_index(self) -> None:
        with TemporaryDirectory() as tmp:
            repo_root = Path(tmp)
            _copy_fixture_tree(repo_root)
            core = BruceCore(repo_root=repo_root)
            processed = core.process("Was ist 17 mal 38?")

            traces_root = repo_root / "traces"
            trace_path = core.persist_trace_append_only(processed.trace, trace_root=traces_root)
            (traces_root / "index.jsonl").unlink()

            found = core.lookup_trace_by_id(processed.trace["trace_id"], trace_root=traces_root)
            self.assertIsNotNone(found)
            assert found is not None
            self.assertEqual(found["trace_id"], processed.trace["trace_id"])
            self.assertTrue(Path(trace_path).exists())

    def test_list_trace_records_with_filters(self) -> None:
        with TemporaryDirectory() as tmp:
            repo_root = Path(tmp)
            _copy_fixture_tree(repo_root)
            core = BruceCore(repo_root=repo_root)
            traces_root = repo_root / "traces"

            success_trace = core.process("Was ist 2 mal 5?").trace
            addition_trace = core.process("Was ist 2 plus 5?").trace
            fail_trace = core.process("Erzaehl mir was ueber Sterne.").trace
            core.persist_trace_append_only(success_trace, trace_root=traces_root)
            core.persist_trace_append_only(addition_trace, trace_root=traces_root)
            core.persist_trace_append_only(fail_trace, trace_root=traces_root)

            success_only = core.list_trace_records(trace_root=traces_root, status="success", limit=10)
            self.assertTrue(len(success_only) >= 1)
            self.assertTrue(all(r.get("status") == "success" for r in success_only))

            day = str(success_trace.get("timestamp", ""))[:10]
            day_records = core.list_trace_records(trace_root=traces_root, day=day, limit=10)
            self.assertTrue(len(day_records) >= 2)

            module_only = core.list_trace_records(
                trace_root=traces_root,
                module_id="MATH.ARITH.ADDITION.001",
                limit=10,
            )
            self.assertTrue(len(module_only) >= 1)
            self.assertTrue(all(r.get("module_id") == "MATH.ARITH.ADDITION.001" for r in module_only))


def _copy_fixture_tree(target_root: Path) -> None:
    source_modules = Path(__file__).resolve().parent.parent / "modules"
    target_modules = target_root / "modules"
    shutil.copytree(source_modules, target_modules)


if __name__ == "__main__":
    unittest.main()
