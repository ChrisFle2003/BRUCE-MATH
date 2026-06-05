import unittest

from bruce.versioning import (
    BruceComponentVersion,
    get_core_component_versions,
    make_version_reference,
    version_reference_from_dict,
    version_reference_to_dict,
)


class TestVersioning(unittest.TestCase):
    def test_make_version_reference(self) -> None:
        ref = make_version_reference("expression_tree_mvp", "v1", "expression_tree", "desc")
        self.assertIsInstance(ref, BruceComponentVersion)
        self.assertEqual(ref.component_id, "expression_tree_mvp")
        self.assertEqual(ref.version, "v1")

    def test_version_reference_to_dict(self) -> None:
        ref = make_version_reference("sequence_pattern_v2", "v2", "sequence_pattern", "Deterministic")
        data = version_reference_to_dict(ref)
        self.assertEqual(data["component_id"], "sequence_pattern_v2")
        self.assertEqual(data["version"], "v2")
        self.assertEqual(data["category"], "sequence_pattern")

    def test_version_reference_from_dict(self) -> None:
        ref = version_reference_from_dict(
            {
                "component_id": "expression_parser_basic",
                "version": "v1",
                "category": "parser",
                "description": "Basic parser",
            }
        )
        self.assertEqual(ref.component_id, "expression_parser_basic")
        self.assertEqual(ref.version, "v1")
        self.assertEqual(ref.category, "parser")

    def test_reject_invalid_category(self) -> None:
        with self.assertRaises(ValueError):
            make_version_reference("x", "v1", "invalid_category")

    def test_reject_missing_component_id(self) -> None:
        with self.assertRaises(ValueError):
            make_version_reference("", "v1", "parser")

    def test_core_component_versions_include_expression_tree(self) -> None:
        versions = get_core_component_versions()
        self.assertTrue(any(v.get("component_id") == "expression_tree_mvp" and v.get("version") == "v1" for v in versions))

    def test_core_component_versions_include_expression_parser(self) -> None:
        versions = get_core_component_versions()
        self.assertTrue(any(v.get("component_id") == "expression_parser_basic" and v.get("version") == "v1" for v in versions))

    def test_core_component_versions_include_sequence_pattern_v2(self) -> None:
        versions = get_core_component_versions()
        self.assertTrue(any(v.get("component_id") == "sequence_pattern_v2" and v.get("version") == "v2" for v in versions))

    def test_core_component_versions_include_rewrite_rules_mvp(self) -> None:
        versions = get_core_component_versions()
        self.assertTrue(any(v.get("component_id") == "rewrite_rules_mvp" and v.get("version") == "v1" for v in versions))

    def test_core_component_versions_include_additive_identity_right(self) -> None:
        versions = get_core_component_versions()
        self.assertTrue(any(v.get("component_id") == "additive_identity_right" and v.get("version") == "v1" for v in versions))

    def test_core_component_versions_include_rewrite_one_pass_mvp(self) -> None:
        versions = get_core_component_versions()
        self.assertTrue(any(v.get("component_id") == "rewrite_one_pass_mvp" and v.get("version") == "v1" for v in versions))

    def test_core_component_versions_include_rewrite_n_passes_mvp(self) -> None:
        versions = get_core_component_versions()
        self.assertTrue(any(v.get("component_id") == "rewrite_n_passes_mvp" and v.get("version") == "v1" for v in versions))

    def test_core_component_versions_include_algebra_simplifier_mvp(self) -> None:
        versions = get_core_component_versions()
        self.assertTrue(any(v.get("component_id") == "algebra_simplifier_mvp" and v.get("version") == "v1" for v in versions))

    def test_core_component_versions_include_mcp_repeated_addition_optimizer(self) -> None:
        versions = get_core_component_versions()
        self.assertTrue(any(v.get("component_id") == "mcp_repeated_addition_optimizer" and v.get("version") == "v1" for v in versions))
        self.assertTrue(any(v.get("component_id") == "repeated_addition_to_multiplication" and v.get("version") == "v1" for v in versions))


if __name__ == "__main__":
    unittest.main()
