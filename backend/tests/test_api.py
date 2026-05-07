"""
HTTP-layer validation tests.

Verifies that invalid inputs (null, wrong type, missing field) are rejected
with HTTP 422 at the Pydantic boundary — not silently accepted and returned
as HTTP 200 success:false.

Run:
    cd backend
    source .venv/bin/activate
    python -m pytest tests/test_api.py -v
"""

import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


# ── helpers ─────────────────────────────────────────────────────────────────────

def post(path: str, body: dict) -> tuple[int, dict]:
    r = client.post(f"/api/intellicore{path}", json=body)
    return r.status_code, r.json()


def assert_422(path: str, body: dict) -> None:
    status, data = post(path, body)
    assert status == 422, f"Expected 422 for {body!r}, got {status}: {data}"
    assert "detail" in data


def assert_200(path: str, body: dict) -> None:
    status, data = post(path, body)
    assert status == 200, f"Expected 200 for {body!r}, got {status}: {data}"


# ── /diff ─────────────────────────────────────────────────────────────────────────

class TestDiffValidation:

    def test_null_left_rejected(self):
        assert_422("/diff", {"left": None, "right": {}})

    def test_null_right_rejected(self):
        assert_422("/diff", {"left": {}, "right": None})

    def test_both_null_rejected(self):
        assert_422("/diff", {"left": None, "right": None})

    def test_string_left_rejected(self):
        assert_422("/diff", {"left": "hello", "right": {}})

    def test_integer_left_rejected(self):
        assert_422("/diff", {"left": 42, "right": {}})

    def test_list_left_rejected(self):
        assert_422("/diff", {"left": [], "right": {}})

    def test_boolean_left_rejected(self):
        assert_422("/diff", {"left": True, "right": {}})

    def test_missing_left_rejected(self):
        assert_422("/diff", {"right": {}})

    def test_missing_right_rejected(self):
        assert_422("/diff", {"left": {}})

    def test_unknown_field_rejected(self):
        assert_422("/diff", {"left": {}, "right": {}, "extra": "bad"})

    def test_empty_dicts_accepted(self):
        assert_200("/diff", {"left": {}, "right": {}})

    def test_valid_request_accepted(self):
        assert_200("/diff", {"left": {"a": 1}, "right": {"a": 2}})

    def test_422_has_field_location(self):
        status, data = post("/diff", {"left": None, "right": {}})
        assert status == 422
        locs = [tuple(e["loc"]) for e in data["detail"]]
        assert any("left" in loc for loc in locs)


# ── /validate ─────────────────────────────────────────────────────────────────

class TestValidateValidation:

    def test_null_left_rejected(self):
        assert_422("/validate", {"left": None, "schema": {}})

    def test_null_schema_rejected(self):
        assert_422("/validate", {"left": {}, "schema": None})

    def test_string_left_rejected(self):
        assert_422("/validate", {"left": "not-an-object", "schema": {}})

    def test_string_schema_rejected(self):
        assert_422("/validate", {"left": {}, "schema": "not-an-object"})

    def test_missing_schema_rejected(self):
        assert_422("/validate", {"left": {}})

    def test_missing_left_rejected(self):
        assert_422("/validate", {"schema": {}})

    def test_valid_request_accepted(self):
        assert_200("/validate", {
            "left": {"name": "Alice"},
            "schema": {"type": "object", "properties": {"name": {"type": "string"}}},
        })


# ── /schema-diff ──────────────────────────────────────────────────────────────

class TestSchemaDiffValidation:

    def test_null_schema_rejected(self):
        assert_422("/schema-diff", {"schema": None, "new_schema": {}})

    def test_null_new_schema_rejected(self):
        assert_422("/schema-diff", {"schema": {}, "new_schema": None})

    def test_string_schema_rejected(self):
        assert_422("/schema-diff", {"schema": "bad", "new_schema": {}})

    def test_integer_new_schema_rejected(self):
        assert_422("/schema-diff", {"schema": {}, "new_schema": 99})

    def test_missing_schema_rejected(self):
        assert_422("/schema-diff", {"new_schema": {}})

    def test_missing_new_schema_rejected(self):
        assert_422("/schema-diff", {"schema": {}})

    def test_valid_request_accepted(self):
        assert_200("/schema-diff", {
            "schema": {"type": "object", "properties": {"id": {"type": "integer"}}},
            "new_schema": {"type": "object", "properties": {"id": {"type": "string"}}},
        })


# ── /coverage ─────────────────────────────────────────────────────────────────

class TestCoverageValidation:

    def test_null_left_rejected(self):
        assert_422("/coverage", {"left": None, "schema": {}})

    def test_null_schema_rejected(self):
        assert_422("/coverage", {"left": {}, "schema": None})

    def test_list_left_rejected(self):
        assert_422("/coverage", {"left": [1, 2], "schema": {}})

    def test_missing_left_rejected(self):
        assert_422("/coverage", {"schema": {}})

    def test_valid_request_accepted(self):
        assert_200("/coverage", {
            "left": {"name": "Alice"},
            "schema": {"type": "object", "properties": {"name": {"type": "string"}}},
        })


# ── /a2a-diff ─────────────────────────────────────────────────────────────────

class TestA2ADiffValidation:

    def test_null_left_rejected(self):
        assert_422("/a2a-diff", {"left": None, "right": {}})

    def test_null_right_rejected(self):
        assert_422("/a2a-diff", {"left": {}, "right": None})

    def test_string_left_rejected(self):
        assert_422("/a2a-diff", {"left": "agent", "right": {}})

    def test_missing_right_rejected(self):
        assert_422("/a2a-diff", {"left": {}})

    def test_unknown_field_rejected(self):
        assert_422("/a2a-diff", {"left": {}, "right": {}, "bogus": True})

    def test_valid_request_accepted(self):
        assert_200("/a2a-diff", {
            "left":  {"name": "Agent A", "version": "1.0", "skills": []},
            "right": {"name": "Agent A", "version": "2.0", "skills": []},
        })
