import re
from typing import Any
from ..processor import AbstractProcessor
from ..models import InputContext, ProcessingResult
from .._log import get_logger

logger = get_logger(__name__)


def _make_error(path: str, message: str) -> dict:
    # Extract the last key segment so the UI can locate the line.
    # ".address.city" → "city",  ".tags[0]" → "tags" (array parent key)
    parts = [p for p in path.replace('[', '.[').split('.') if p]
    last = parts[-1] if parts else ''
    key = last.split('[')[0]
    return {"path": path, "key": key, "message": message}


def _validate_structured(instance: Any, schema: Any, path: str = "") -> list[dict]:
    errors = []
    loc = path or "."

    schema_type = schema.get("type") if isinstance(schema, dict) else None

    if schema_type:
        type_map = {
            "object": dict, "array": list, "string": str,
            "number": (int, float), "integer": int,
            "boolean": bool, "null": type(None),
        }
        expected = type_map.get(schema_type)
        if expected and not isinstance(instance, expected):
            errors.append(_make_error(loc, f"expected type '{schema_type}', got {type(instance).__name__}"))
            return errors

    if not isinstance(schema, dict):
        return errors

    if "enum" in schema and instance not in schema["enum"]:
        errors.append(_make_error(loc, f"{instance!r} not in enum {schema['enum']}"))

    if "const" in schema and instance != schema["const"]:
        errors.append(_make_error(loc, f"expected const {schema['const']!r}, got {instance!r}"))

    if schema_type == "object" and isinstance(instance, dict):
        for key in schema.get("required", []):
            if key not in instance:
                errors.append(_make_error(loc, f"missing required property '{key}'"))

        for key, sub_schema in schema.get("properties", {}).items():
            if key in instance:
                errors.extend(_validate_structured(instance[key], sub_schema, f"{loc}.{key}"))

        if schema.get("additionalProperties") is False:
            for key in set(instance) - set(schema.get("properties", {})):
                errors.append(_make_error(loc, f"additional property '{key}' not allowed"))

    if schema_type == "array" and isinstance(instance, list):
        items_schema = schema.get("items")
        if items_schema:
            for i, item in enumerate(instance):
                errors.extend(_validate_structured(item, items_schema, f"{loc}[{i}]"))
        if (min_items := schema.get("minItems")) is not None and len(instance) < min_items:
            errors.append(_make_error(loc, f"array length {len(instance)} < minItems {min_items}"))
        if (max_items := schema.get("maxItems")) is not None and len(instance) > max_items:
            errors.append(_make_error(loc, f"array length {len(instance)} > maxItems {max_items}"))

    if schema_type == "string" and isinstance(instance, str):
        if (min_len := schema.get("minLength")) is not None and len(instance) < min_len:
            errors.append(_make_error(loc, f"string length {len(instance)} < minLength {min_len}"))
        if (max_len := schema.get("maxLength")) is not None and len(instance) > max_len:
            errors.append(_make_error(loc, f"string length {len(instance)} > maxLength {max_len}"))
        if pattern := schema.get("pattern"):
            if not re.search(pattern, instance):
                errors.append(_make_error(loc, f"{instance!r} does not match pattern {pattern!r}"))

    if schema_type in ("number", "integer") and isinstance(instance, (int, float)):
        if (minimum := schema.get("minimum")) is not None and instance < minimum:
            errors.append(_make_error(loc, f"{instance} < minimum {minimum}"))
        if (maximum := schema.get("maximum")) is not None and instance > maximum:
            errors.append(_make_error(loc, f"{instance} > maximum {maximum}"))

    return errors


class ValidationProcessor(AbstractProcessor):

    def get_name(self) -> str:
        return "ValidationProcessor"

    def process(self, context: InputContext) -> ProcessingResult:
        if context.left is None or context.schema is None:
            logger.warning("validate requires both 'left' and 'schema'; one is None")
            return ProcessingResult(
                success=False,
                errors=[{"message": "'left' (data) and 'schema' are required for validate"}],
            )

        logger.debug("validating document against schema")
        validation_errors = _validate_structured(context.left, context.schema)

        if validation_errors:
            logger.warning("validation failed with %d error(s)", len(validation_errors))
        else:
            logger.debug("document is valid")

        return ProcessingResult(
            success=not bool(validation_errors),
            data={"valid": not bool(validation_errors), "error_count": len(validation_errors)},
            errors=validation_errors,
        )
