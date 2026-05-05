"""
Comprehensive tests for all four IntelliCore use cases:

  UC1 — Validation diff   : JSON violates its schema (missing, type, extra, enum)
  UC2 — Schema evolution  : v1 vs v2 schema, breaking vs non-breaking changes
  UC3 — Structural coverage: which schema paths are covered / missing / extra in JSON
  UC4 — A2A card diff     : agent card versions, skills/capabilities added/removed/updated
"""

import unittest
from app.intellicore import build_default_core, InputContext


# ─── helpers ──────────────────────────────────────────────────────────────────────────────

def run(operation: str, **kwargs) -> object:
    return build_default_core().execute(InputContext(operation=operation, **kwargs))


def error_messages(result) -> list[str]:
    return [e["message"] for e in result.errors]


def warning_messages(result) -> list[str]:
    return [w["message"] for w in result.warnings]


# ═══════════════════════════════════════════════════════════════════════════════
# UC1 — VALIDATION DIFF
# ═══════════════════════════════════════════════════════════════════════════════

class TestValidationDiff(unittest.TestCase):
    """UC1: Show where a JSON document violates its schema."""

    def test_single_missing_required_field(self):
        r = run(
            "validate",
            left={"name": "John"},
            schema={
                "type": "object",
                "required": ["name", "email"],
                "properties": {
                    "name": {"type": "string"},
                    "email": {"type": "string"},
                },
            },
        )
        self.assertFalse(r.success)
        self.assertTrue(any("email" in m for m in error_messages(r)))

    def test_multiple_missing_required_fields(self):
        r = run(
            "validate",
            left={},
            schema={
                "type": "object",
                "required": ["id", "name", "email"],
                "properties": {
                    "id": {"type": "integer"},
                    "name": {"type": "string"},
                    "email": {"type": "string"},
                },
            },
        )
        self.assertFalse(r.success)
        msgs = error_messages(r)
        self.assertTrue(any("id" in m for m in msgs))
        self.assertTrue(any("name" in m for m in msgs))
        self.assertTrue(any("email" in m for m in msgs))

    def test_top_level_type_mismatch(self):
        r = run(
            "validate",
            left={"age": "thirty"},
            schema={"type": "object", "properties": {"age": {"type": "integer"}}},
        )
        self.assertFalse(r.success)
        self.assertTrue(any(".age" in e["path"] for e in r.errors))
        self.assertTrue(any("integer" in m for m in error_messages(r)))

    def test_nested_type_mismatch_reports_correct_path(self):
        r = run(
            "validate",
            left={"user": {"name": 123}},
            schema={
                "type": "object",
                "properties": {
                    "user": {
                        "type": "object",
                        "properties": {"name": {"type": "string"}},
                    }
                },
            },
        )
        self.assertFalse(r.success)
        self.assertTrue(any(".user.name" in e["path"] for e in r.errors))

    def test_array_item_type_mismatch(self):
        r = run(
            "validate",
            left={"scores": [10, "twenty", 30]},
            schema={
                "type": "object",
                "properties": {
                    "scores": {"type": "array", "items": {"type": "integer"}}
                },
            },
        )
        self.assertFalse(r.success)
        self.assertTrue(any("[1]" in e["path"] for e in r.errors))

    def test_extra_property_blocked(self):
        r = run(
            "validate",
            left={"name": "John", "hacker_field": "injected"},
            schema={
                "type": "object",
                "properties": {"name": {"type": "string"}},
                "additionalProperties": False,
            },
        )
        self.assertFalse(r.success)
        self.assertTrue(any("hacker_field" in m for m in error_messages(r)))

    def test_extra_property_allowed_by_default(self):
        r = run(
            "validate",
            left={"name": "John", "extra": "ok"},
            schema={"type": "object", "properties": {"name": {"type": "string"}}},
        )
        self.assertTrue(r.success)

    def test_enum_violation(self):
        r = run(
            "validate",
            left={"status": "pending"},
            schema={
                "type": "object",
                "properties": {
                    "status": {"type": "string", "enum": ["active", "inactive"]}
                },
            },
        )
        self.assertFalse(r.success)
        self.assertTrue(any("enum" in m for m in error_messages(r)))

    def test_enum_valid_value_passes(self):
        r = run(
            "validate",
            left={"status": "active"},
            schema={
                "type": "object",
                "properties": {
                    "status": {"type": "string", "enum": ["active", "inactive"]}
                },
            },
        )
        self.assertTrue(r.success)

    def test_string_pattern_violation(self):
        r = run(
            "validate",
            left={"email": "not-an-email"},
            schema={
                "type": "object",
                "properties": {
                    "email": {"type": "string", "pattern": r"^[\w.]+@[\w.]+$"}
                },
            },
        )
        self.assertFalse(r.success)
        self.assertTrue(any("pattern" in m for m in error_messages(r)))

    def test_string_min_length_violation(self):
        r = run(
            "validate",
            left={"password": "ab"},
            schema={
                "type": "object",
                "properties": {"password": {"type": "string", "minLength": 8}},
            },
        )
        self.assertFalse(r.success)
        self.assertTrue(any("minLength" in m for m in error_messages(r)))

    def test_number_above_maximum(self):
        r = run(
            "validate",
            left={"age": 200},
            schema={
                "type": "object",
                "properties": {"age": {"type": "integer", "minimum": 0, "maximum": 120}},
            },
        )
        self.assertFalse(r.success)
        self.assertTrue(any("maximum" in m for m in error_messages(r)))

    def test_number_below_minimum(self):
        r = run(
            "validate",
            left={"temperature": -300},
            schema={
                "type": "object",
                "properties": {
                    "temperature": {"type": "number", "minimum": -273.15}
                },
            },
        )
        self.assertFalse(r.success)
        self.assertTrue(any("minimum" in m for m in error_messages(r)))

    def test_fully_valid_document(self):
        r = run(
            "validate",
            left={"name": "Alice", "email": "alice@example.com", "age": 28},
            schema={
                "type": "object",
                "required": ["name", "email"],
                "properties": {
                    "name": {"type": "string"},
                    "email": {"type": "string"},
                    "age": {"type": "integer", "minimum": 0},
                },
            },
        )
        self.assertTrue(r.success)
        self.assertEqual(r.errors, [])
        self.assertEqual(r.data["valid"], True)

    def test_missing_left_returns_error(self):
        r = run("validate", left=None, schema={"type": "object"})
        self.assertFalse(r.success)
        self.assertTrue(len(r.errors) > 0)

    def test_missing_schema_returns_error(self):
        r = run("validate", left={"key": "val"}, schema=None)
        self.assertFalse(r.success)


# ═══════════════════════════════════════════════════════════════════════════════
# UC2 — SCHEMA EVOLUTION DIFF
# ═══════════════════════════════════════════════════════════════════════════════

SCHEMA_V1 = {
    "type": "object",
    "required": ["id", "name"],
    "properties": {
        "id": {"type": "integer"},
        "name": {"type": "string"},
        "age": {"type": "integer"},
    },
}

SCHEMA_V2_ADDITIVE = {
    "type": "object",
    "required": ["id", "name"],
    "properties": {
        "id": {"type": "integer"},
        "name": {"type": "string"},
        "age": {"type": "integer"},
        "email": {"type": "string"},   # added — non-breaking
    },
}

SCHEMA_V2_BREAKING = {
    "type": "object",
    "required": ["id", "name"],
    "properties": {
        "id": {"type": "string"},      # type changed integer→string — BREAKING
        "name": {"type": "string"},
        # age removed — BREAKING
        "email": {"type": "string"},   # added — non-breaking
    },
}


class TestSchemaEvolutionDiff(unittest.TestCase):
    """UC2: Compare two schema versions and classify changes."""

    def test_identical_schemas_produce_no_changes(self):
        r = run("schema_diff", schema=SCHEMA_V1, new_schema=SCHEMA_V1)
        self.assertTrue(r.success)
        self.assertEqual(r.data["total"], 0)
        self.assertEqual(r.data["breaking"], 0)

    def test_additive_change_is_non_breaking(self):
        r = run("schema_diff", schema=SCHEMA_V1, new_schema=SCHEMA_V2_ADDITIVE)
        self.assertTrue(r.success)
        self.assertGreater(r.data["total"], 0)
        self.assertEqual(r.data["breaking"], 0)
        changes = r.data["changes"]
        self.assertTrue(any(c["change"] == "ADDED" and not c["breaking"] for c in changes))

    def test_removed_property_is_breaking(self):
        r = run("schema_diff", schema=SCHEMA_V1, new_schema=SCHEMA_V2_BREAKING)
        self.assertTrue(r.success)
        self.assertGreater(r.data["breaking"], 0)
        breaking_changes = [c for c in r.data["changes"] if c["breaking"]]
        paths = [c["path"] for c in breaking_changes]
        self.assertTrue(any("age" in p for p in paths))

    def test_type_change_is_breaking(self):
        r = run("schema_diff", schema=SCHEMA_V1, new_schema=SCHEMA_V2_BREAKING)
        breaking_changes = [c for c in r.data["changes"] if c["breaking"]]
        self.assertTrue(
            any(c["change"] == "TYPE_CHANGED" for c in breaking_changes)
            or any(c["change"] == "MODIFIED" and c["breaking"] for c in r.data["changes"])
        )

    def test_breaking_changes_emit_warning(self):
        r = run("schema_diff", schema=SCHEMA_V1, new_schema=SCHEMA_V2_BREAKING)
        self.assertTrue(any("breaking" in w.lower() for w in warning_messages(r)))

    def test_required_field_added_is_detected(self):
        v2 = {**SCHEMA_V1, "required": ["id", "name", "age"]}
        r = run("schema_diff", schema=SCHEMA_V1, new_schema=v2)
        self.assertGreater(r.data["total"], 0)

    def test_missing_schema_input_returns_error(self):
        r = run("schema_diff", schema=None, new_schema=SCHEMA_V1)
        self.assertFalse(r.success)


# ═══════════════════════════════════════════════════════════════════════════════
# UC3 — STRUCTURAL COVERAGE
# ═══════════════════════════════════════════════════════════════════════════════

COVERAGE_SCHEMA = {
    "type": "object",
    "properties": {
        "name": {"type": "string"},
        "email": {"type": "string"},
        "age": {"type": "integer"},
        "address": {
            "type": "object",
            "properties": {
                "street": {"type": "string"},
                "city": {"type": "string"},
            },
        },
    },
}


class TestStructuralCoverage(unittest.TestCase):
    """UC3: Show which schema paths are covered, missing, or extra in a JSON."""

    def test_full_coverage(self):
        r = run(
            "structural_coverage",
            left={
                "name": "Alice",
                "email": "alice@x.com",
                "age": 30,
                "address": {"street": "1 Main St", "city": "Springfield"},
            },
            schema=COVERAGE_SCHEMA,
        )
        self.assertTrue(r.success)
        self.assertEqual(r.data["missing"], [])
        self.assertEqual(r.data["extra"], [])
        self.assertEqual(r.data["coverage_pct"], 100.0)

    def test_partial_coverage_reports_missing(self):
        r = run(
            "structural_coverage",
            left={"name": "Alice", "age": 30},
            schema=COVERAGE_SCHEMA,
        )
        self.assertTrue(r.success)
        self.assertIn("email", r.data["missing"])
        self.assertIn("address", r.data["missing"])
        self.assertLess(r.data["coverage_pct"], 100.0)

    def test_extra_keys_reported(self):
        r = run(
            "structural_coverage",
            left={"name": "Alice", "unknown_field": "?"},
            schema=COVERAGE_SCHEMA,
        )
        self.assertTrue(r.success)
        self.assertIn("unknown_field", r.data["extra"])

    def test_nested_missing_paths_reported(self):
        r = run(
            "structural_coverage",
            left={"name": "Alice", "address": {"street": "1 Main St"}},
            schema=COVERAGE_SCHEMA,
        )
        self.assertTrue(r.success)
        self.assertIn("address.city", r.data["missing"])
        self.assertIn("address.street", r.data["covered"])

    def test_coverage_percentage_calculated_correctly(self):
        r = run(
            "structural_coverage",
            left={"name": "Alice", "age": 30},
            schema={
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "age": {"type": "integer"},
                    "email": {"type": "string"},
                    "phone": {"type": "string"},
                },
            },
        )
        self.assertTrue(r.success)
        self.assertEqual(r.data["coverage_pct"], 50.0)

    def test_empty_json_against_schema(self):
        r = run("structural_coverage", left={}, schema=COVERAGE_SCHEMA)
        self.assertTrue(r.success)
        self.assertEqual(r.data["covered"], [])
        self.assertEqual(r.data["coverage_pct"], 0.0)

    def test_missing_input_returns_error(self):
        r = run("structural_coverage", left=None, schema=COVERAGE_SCHEMA)
        self.assertFalse(r.success)

    def test_warnings_emitted_for_missing_and_extra(self):
        r = run(
            "structural_coverage",
            left={"name": "Alice", "rogue": "field"},
            schema=COVERAGE_SCHEMA,
        )
        msgs = warning_messages(r)
        self.assertTrue(any("not covered" in m for m in msgs))
        self.assertTrue(any("extra" in m for m in msgs))


# ═══════════════════════════════════════════════════════════════════════════════
# UC4 — A2A AGENT CARD DIFF
# ═══════════════════════════════════════════════════════════════════════════════

CARD_V1 = {
    "name": "Agent Alpha",
    "version": "1.0",
    "skills": [
        {"id": "s1", "name": "text_analysis", "version": "1.0"},
        {"id": "s2", "name": "translation", "version": "1.0"},
    ],
    "capabilities": ["read", "write"],
}

CARD_V2 = {
    "name": "Agent Alpha",
    "version": "2.0",
    "skills": [
        {"id": "s1", "name": "text_analysis", "version": "2.0"},   # updated
        {"id": "s3", "name": "summarization", "version": "1.0"},   # added
    ],
    "capabilities": ["read", "write", "execute"],                  # execute added
}

CARD_V3_MAJOR = {
    "name": "Agent Beta",
    "version": "3.0",
    "skills": [],                                                   # all removed
    "capabilities": ["read"],
    "tools": [
        {"id": "t1", "name": "web_search"},
    ],
}


class TestA2ACardDiff(unittest.TestCase):
    """UC4: Compare two A2A agent card versions."""

    def _run(self, left, right):
        return run("a2a_diff", left=left, right=right)

    def test_skill_added(self):
        r = self._run(CARD_V1, CARD_V2)
        self.assertTrue(r.success)
        skills = r.data["sections"]["skills"]
        self.assertEqual(skills["counts"]["added"], 1)
        self.assertEqual(skills["added"][0]["id"], "s3")

    def test_skill_removed(self):
        r = self._run(CARD_V1, CARD_V2)
        skills = r.data["sections"]["skills"]
        self.assertEqual(skills["counts"]["removed"], 1)
        self.assertEqual(skills["removed"][0]["id"], "s2")

    def test_skill_updated(self):
        r = self._run(CARD_V1, CARD_V2)
        skills = r.data["sections"]["skills"]
        self.assertEqual(skills["counts"]["updated"], 1)
        self.assertEqual(skills["updated"][0]["id"], "s1")
        self.assertTrue(len(skills["updated"][0]["changes"]) > 0)

    def test_skill_summary_counts_correct(self):
        r = self._run(CARD_V1, CARD_V2)
        summary = r.data["summary"]["skills"]
        self.assertEqual(summary, {"added": 1, "removed": 1, "updated": 1})

    def test_all_skills_removed_is_breaking(self):
        r = self._run(CARD_V1, CARD_V3_MAJOR)
        self.assertTrue(r.data["has_breaking_changes"])

    def test_capability_added(self):
        r = self._run(CARD_V1, CARD_V2)
        caps = r.data["sections"]["capabilities"]
        self.assertEqual(caps["counts"]["added"], 1)
        self.assertIn("execute", caps["added"])

    def test_capability_removed(self):
        r = self._run(CARD_V1, CARD_V3_MAJOR)
        caps = r.data["sections"]["capabilities"]
        self.assertEqual(caps["counts"]["removed"], 1)
        self.assertIn("write", caps["removed"])

    def test_capability_unchanged_shows_zero(self):
        r = self._run(CARD_V1, CARD_V1)
        caps = r.data["sections"].get("capabilities", {})
        counts = caps.get("counts", {"added": 0, "removed": 0, "updated": 0})
        self.assertEqual(counts["added"], 0)
        self.assertEqual(counts["removed"], 0)

    def test_new_section_detected(self):
        r = self._run(CARD_V1, CARD_V3_MAJOR)
        self.assertIn("tools", r.data["sections"])
        self.assertEqual(r.data["sections"]["tools"]["counts"]["added"], 1)

    def test_version_field_change_in_raw_diff(self):
        r = self._run(CARD_V1, CARD_V2)
        raw = r.data["raw_diff"]
        self.assertTrue(any(c["path"] == "version" for c in raw))

    def test_identical_cards_produce_no_changes(self):
        r = self._run(CARD_V1, CARD_V1)
        self.assertTrue(r.success)
        self.assertEqual(r.data["total_changes"], 0)
        self.assertFalse(r.data["has_breaking_changes"])

    def test_breaking_change_warning_emitted(self):
        r = self._run(CARD_V1, CARD_V3_MAJOR)
        self.assertTrue(any("breaking" in w.lower() for w in warning_messages(r)))

    def test_missing_left_card_returns_error(self):
        r = run("a2a_diff", left=None, right=CARD_V2)
        self.assertFalse(r.success)

    def test_missing_right_card_returns_error(self):
        r = run("a2a_diff", left=CARD_V1, right=None)
        self.assertFalse(r.success)


# ═══════════════════════════════════════════════════════════════════════════════
# CROSS-CUTTING — PIPELINE / ORCHESTRATOR
# ═══════════════════════════════════════════════════════════════════════════════

class TestOrchestrator(unittest.TestCase):

    def test_unsupported_operation_raises(self):
        core = build_default_core()
        with self.assertRaises(ValueError):
            core.execute(InputContext(operation="nonexistent"))

    def test_all_operations_registered(self):
        from app.intellicore.pipelines import PIPELINES
        expected = {"diff", "validate", "schema_diff", "structural_coverage", "a2a_diff"}
        self.assertEqual(set(PIPELINES.keys()), expected)


if __name__ == "__main__":
    unittest.main(verbosity=2)
