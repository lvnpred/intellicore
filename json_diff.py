#!/usr/bin/env python3
"""
json_diff.py — Compare two JSON files or validate a JSON file against a JSON Schema.

Usage:
  python json_diff.py diff file_a.json file_b.json
  python json_diff.py validate data.json schema.json
  python json_diff.py schema-diff schema_a.json schema_b.json
"""

import argparse
import json
import logging
import sys

# from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)


def _configure_logging(level: str, json_format: bool = False) -> None:
    fmt = (
        '{"time":"%(asctime)s","level":"%(levelname)s","logger":"%(name)s","message":"%(message)s"}'
        if json_format
        else "%(asctime)s  %(levelname)-8s  %(name)s  %(message)s"
    )
    handler = logging.StreamHandler(sys.stderr)
    handler.setFormatter(logging.Formatter(fmt, datefmt="%Y-%m-%dT%H:%M:%S"))
    root = logging.getLogger()
    root.handlers.clear()
    root.addHandler(handler)
    root.setLevel(getattr(logging, level.upper(), logging.WARNING))


def load_json(path: str) -> Any:
    try:
        with open(path) as f:
            return json.load(f)
    except FileNotFoundError:
        logger.error("file not found: %s", path)
        print(f"Error: file not found — {path}", file=sys.stderr)
        sys.exit(2)
    except json.JSONDecodeError as exc:
        logger.error("invalid JSON in %s: %s", path, exc)
        print(f"Error: invalid JSON in {path} — {exc}", file=sys.stderr)
        sys.exit(2)


# ── JSON diff ──────────────────────────────────────────────────────────────────────────────────


def diff_values(a: Any, b: Any, path: str = "") -> list[str]:
    diffs = []

    if type(a) != type(b):
        diffs.append(
            f"{path or '.'}: type changed {type(a).__name__} → {type(b).__name__}  ({a!r} → {b!r})"
        )
        return diffs

    if isinstance(a, dict):
        all_keys = set(a) | set(b)
        for key in sorted(all_keys):
            child = f"{path}.{key}" if path else key
            if key not in a:
                diffs.append(f"{child}: added {b[key]!r}")
            elif key not in b:
                diffs.append(f"{child}: removed {a[key]!r}")
            else:
                diffs.extend(diff_values(a[key], b[key], child))

    elif isinstance(a, list):
        for i, (va, vb) in enumerate(zip(a, b)):
            diffs.extend(diff_values(va, vb, f"{path}[{i}]"))
        for i in range(len(b), len(a)):
            diffs.append(f"{path}[{i}]: removed {a[i]!r}")
        for i in range(len(a), len(b)):
            diffs.append(f"{path}[{i}]: added {b[i]!r}")

    else:
        if a != b:
            diffs.append(f"{path or '.'}: {a!r} → {b!r}")

    return diffs


def cmd_diff(args: argparse.Namespace) -> int:
    logger.info("diff  %s  %s", args.file_a, args.file_b)
    a = load_json(args.file_a)
    b = load_json(args.file_b)
    diffs = diff_values(a, b)
    if not diffs:
        print("No differences found.")
        logger.debug("no differences found between %s and %s", args.file_a, args.file_b)
        return 0
    logger.debug("%d difference(s) found", len(diffs))
    print(f"{len(diffs)} difference(s) between {args.file_a} and {args.file_b}:\n")
    for d in diffs:
        print(f"  {d}")
    return 1


# ── JSON Schema validation ─────────────────────────────────────────────────────────────────────────────


def _validate(instance: Any, schema: Any, path: str = "") -> list[str]:
    errors = []
    loc = path or "."

    schema_type = schema.get("type") if isinstance(schema, dict) else None

    if schema_type:
        type_map = {
            "object": dict,
            "array": list,
            "string": str,
            "number": (int, float),
            "integer": int,
            "boolean": bool,
            "null": type(None),
        }
        expected = type_map.get(schema_type)
        if expected and not isinstance(instance, expected):
            errors.append(
                f"{loc}: expected type '{schema_type}', got {type(instance).__name__}"
            )
            return errors

    if isinstance(schema, dict):
        if "enum" in schema and instance not in schema["enum"]:
            errors.append(f"{loc}: {instance!r} not in enum {schema['enum']}")

        if "const" in schema and instance != schema["const"]:
            errors.append(
                f"{loc}: expected const {schema['const']!r}, got {instance!r}"
            )

        if schema_type == "object" and isinstance(instance, dict):
            required = schema.get("required", [])
            for key in required:
                if key not in instance:
                    errors.append(f"{loc}: missing required property '{key}'")

            props = schema.get("properties", {})
            for key, sub_schema in props.items():
                if key in instance:
                    errors.extend(_validate(instance[key], sub_schema, f"{loc}.{key}"))

            additional = schema.get("additionalProperties")
            if additional is False:
                extra = set(instance) - set(props)
                for key in extra:
                    errors.append(f"{loc}: additional property '{key}' not allowed")

        if schema_type == "array" and isinstance(instance, list):
            items_schema = schema.get("items")
            if items_schema:
                for i, item in enumerate(instance):
                    errors.extend(_validate(item, items_schema, f"{loc}[{i}]"))
            min_items = schema.get("minItems")
            max_items = schema.get("maxItems")
            if min_items is not None and len(instance) < min_items:
                errors.append(
                    f"{loc}: array length {len(instance)} < minItems {min_items}"
                )
            if max_items is not None and len(instance) > max_items:
                errors.append(
                    f"{loc}: array length {len(instance)} > maxItems {max_items}"
                )

        if schema_type == "string" and isinstance(instance, str):
            min_len = schema.get("minLength")
            max_len = schema.get("maxLength")
            if min_len is not None and len(instance) < min_len:
                errors.append(
                    f"{loc}: string length {len(instance)} < minLength {min_len}"
                )
            if max_len is not None and len(instance) > max_len:
                errors.append(
                    f"{loc}: string length {len(instance)} > maxLength {max_len}"
                )
            pattern = schema.get("pattern")
            if pattern:
                import re

                if not re.search(pattern, instance):
                    errors.append(
                        f"{loc}: {instance!r} does not match pattern {pattern!r}"
                    )

        if schema_type in ("number", "integer") and isinstance(instance, (int, float)):
            minimum = schema.get("minimum")
            maximum = schema.get("maximum")
            if minimum is not None and instance < minimum:
                errors.append(f"{loc}: {instance} < minimum {minimum}")
            if maximum is not None and instance > maximum:
                errors.append(f"{loc}: {instance} > maximum {maximum}")

    return errors


def cmd_validate(args: argparse.Namespace) -> int:
    logger.info("validate  %s  against  %s", args.data, args.schema)
    data = load_json(args.data)
    schema = load_json(args.schema)
    errors = _validate(data, schema)
    if not errors:
        print(f"{args.data} is valid against {args.schema}.")
        logger.debug("document is valid")
        return 0
    logger.warning("%d validation error(s) in %s", len(errors), args.data)
    print(f"{len(errors)} validation error(s) in {args.data}:\n")
    for e in errors:
        print(f"  {e}")
    return 1


# ── Schema structural diff ─────────────────────────────────────────────────────────────────────────────


def cmd_schema_diff(args: argparse.Namespace) -> int:
    logger.info("schema-diff  %s  %s", args.schema_a, args.schema_b)
    a = load_json(args.schema_a)
    b = load_json(args.schema_b)
    diffs = diff_values(a, b)
    if not diffs:
        print("Schemas are structurally identical.")
        logger.debug("schemas are identical")
        return 0
    logger.debug("%d schema difference(s) found", len(diffs))
    print(
        f"{len(diffs)} schema difference(s) between {args.schema_a} and {args.schema_b}:\n"
    )
    for d in diffs:
        print(f"  {d}")
    return 1


# ── CLI ────────────────────────────────────────────────────────────────────────────────────


def main() -> int:
    parser = argparse.ArgumentParser(
        description="JSON diff and schema validation utility."
    )
    parser.add_argument(
        "--log-level",
        default="WARNING",
        choices=["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"],
        metavar="LEVEL",
        help="logging level (default: WARNING)",
    )
    parser.add_argument(
        "--log-format",
        default="plain",
        choices=["plain", "json"],
        help="log output format (default: plain)",
    )

    sub = parser.add_subparsers(dest="command", required=True)

    p_diff = sub.add_parser("diff", help="Diff two JSON files")
    p_diff.add_argument("file_a")
    p_diff.add_argument("file_b")

    p_val = sub.add_parser(
        "validate", help="Validate a JSON file against a JSON Schema"
    )
    p_val.add_argument("data", help="JSON data file")
    p_val.add_argument("schema", help="JSON Schema file")

    p_sd = sub.add_parser("schema-diff", help="Compare two JSON schemas structurally")
    p_sd.add_argument("schema_a")
    p_sd.add_argument("schema_b")

    args = parser.parse_args()
    _configure_logging(level=args.log_level, json_format=(args.log_format == "json"))
    logger.debug("CLI started  command=%s", args.command)

    dispatch = {
        "diff": cmd_diff,
        "validate": cmd_validate,
        "schema-diff": cmd_schema_diff,
    }
    return dispatch[args.command](args)


if __name__ == "__main__":
    sys.exit(main())
