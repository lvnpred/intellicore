import copy

from ..processor import AbstractProcessor
from ..models import InputContext, ProcessingResult
from .diff import _diff_structured
from .._log import get_logger

logger = get_logger(__name__)


# ── Layer 1: $ref resolution ──────────────────────────────────────────────────

def _follow_ref(ref: str, root: dict) -> dict:
    """Resolve a JSON Pointer $ref like '#/definitions/Foo' or '#/$defs/Foo'."""
    if not ref.startswith("#/"):
        return {}  # external refs not supported
    parts = ref[2:].split("/")
    node = root
    for part in parts:
        part = part.replace("~1", "/").replace("~0", "~")
        if not isinstance(node, dict) or part not in node:
            return {}
        node = node[part]
    return copy.deepcopy(node) if isinstance(node, dict) else {}


def _resolve_refs(schema: object, root: dict, _depth: int = 0) -> object:
    """Recursively inline all $ref pointers against root document."""
    if _depth > 20:  # guard against circular refs
        return schema
    if isinstance(schema, list):
        return [_resolve_refs(v, root, _depth) for v in schema]
    if not isinstance(schema, dict):
        return schema
    if "$ref" in schema:
        resolved = _follow_ref(schema["$ref"], root)
        siblings = {k: v for k, v in schema.items() if k != "$ref"}
        return _resolve_refs({**resolved, **siblings}, root, _depth + 1)
    return {k: _resolve_refs(v, root, _depth) for k, v in schema.items()}


# ── Layer 2: allOf merging ────────────────────────────────────────────────────

def _merge_all_of(schema: object) -> object:
    """Flatten allOf by merging subschemas into the parent."""
    if isinstance(schema, list):
        return [_merge_all_of(v) for v in schema]
    if not isinstance(schema, dict):
        return schema

    schema = {k: _merge_all_of(v) for k, v in schema.items()}

    if "allOf" not in schema:
        return schema

    merged = {k: v for k, v in schema.items() if k != "allOf"}
    for sub in schema["allOf"]:
        if not isinstance(sub, dict):
            continue
        if "properties" in sub:
            merged.setdefault("properties", {})
            merged["properties"].update(sub["properties"])
        if "required" in sub:
            existing = set(merged.get("required", []))
            merged["required"] = sorted(existing | set(sub["required"]))
        for key in ("type", "description", "additionalProperties", "title"):
            if key in sub and key not in merged:
                merged[key] = sub[key]
        for key in ("minimum", "minLength", "minItems"):
            if key in sub:
                merged[key] = max(merged.get(key, sub[key]), sub[key])
        for key in ("maximum", "maxLength", "maxItems"):
            if key in sub:
                existing_val = merged.get(key)
                merged[key] = min(existing_val, sub[key]) if existing_val is not None else sub[key]
    return merged


# ── Layer 3: normalization ────────────────────────────────────────────────────

def _normalize(schema: object) -> object:
    """Strip keys that are semantically equivalent to absent."""
    if isinstance(schema, list):
        return [_normalize(v) for v in schema]
    if not isinstance(schema, dict):
        return schema

    out = {}
    for k, v in schema.items():
        v = _normalize(v)
        if k == "type" and isinstance(v, list) and len(v) == 1:
            v = v[0]
        if k == "required" and v == []:
            continue
        if k == "additionalProperties" and v is True:
            continue
        if k in ("minLength", "minItems") and v == 0:
            continue
        out[k] = v

    if "required" in out and isinstance(out["required"], list):
        out["required"] = sorted(out["required"])
    if "enum" in out and isinstance(out["enum"], list):
        try:
            out["enum"] = sorted(out["enum"])
        except TypeError:
            pass  # mixed-type enums — leave unsorted

    return out


# ── Layer 4: semantic breaking-change classification ──────────────────────────

def _last_key(path: str) -> str:
    return path.split(".")[-1].split("[")[0]


def _parent_is_properties(path: str) -> bool:
    """True when the direct parent segment in path is 'properties'."""
    segs = [p.split("[")[0] for p in path.split(".") if p]
    return (
        len(segs) >= 2
        and segs[-2] == "properties"
        and "[" not in path.split(".")[-1]
    )


def _classify_changes(raw: list, old: dict, new: dict) -> list:
    old_req = set(old.get("required", []))
    new_req = set(new.get("required", []))
    req_grew = bool(new_req - old_req)

    return [{**c, "breaking": _is_breaking(c, req_grew)} for c in raw]


def _is_breaking(change: dict, req_grew: bool) -> bool:
    path: str = change["path"]
    kind: str = change["change"]

    if kind == "TYPE_CHANGED":
        return True

    # required array: breaking only when net additions exist
    if "required[" in path or path == "required":
        return req_grew

    # whole property definition removed
    if kind == "REMOVED" and _parent_is_properties(path):
        return True

    # type field value changed
    if kind == "MODIFIED" and _last_key(path) == "type":
        return True

    # additionalProperties: false introduced (restricts additional fields)
    if _last_key(path) == "additionalProperties":
        if kind in ("ADDED", "MODIFIED") and change.get("new") is False:
            return True

    # constraint tightening
    if kind in ("ADDED", "MODIFIED"):
        key = _last_key(path)
        if key in ("minLength", "minimum", "minItems", "minProperties"):
            if (change.get("new") or 0) > (change.get("old") or 0):
                return True
        if key in ("maxLength", "maximum", "maxItems", "maxProperties"):
            new_val = change.get("new")
            old_val = change.get("old")
            if new_val is not None and (old_val is None or new_val < old_val):
                return True

    # enum narrowed (a valid value was removed)
    if kind == "REMOVED" and "enum[" in path:
        return True

    return False


# ── Processor ─────────────────────────────────────────────────────────────────

class SchemaDiffProcessor(AbstractProcessor):

    def get_name(self) -> str:
        return "SchemaDiffProcessor"

    def process(self, context: InputContext) -> ProcessingResult:
        if context.schema is None or context.new_schema is None:
            logger.warning("schema_diff requires both 'schema' and 'new_schema'; one is None")
            return ProcessingResult(
                success=False,
                errors=[{"message": "'schema' and 'new_schema' are required for schema_diff"}],
            )

        old_raw = context.schema
        new_raw = context.new_schema

        old = _normalize(_merge_all_of(_resolve_refs(copy.deepcopy(old_raw), old_raw)))
        new = _normalize(_merge_all_of(_resolve_refs(copy.deepcopy(new_raw), new_raw)))

        raw = _diff_structured(old, new)
        changes = _classify_changes(raw, old, new)
        breaking_count = sum(1 for c in changes if c["breaking"])

        logger.debug("schema diff: %d change(s), %d breaking", len(changes), breaking_count)
        if breaking_count:
            logger.warning("schema diff detected %d breaking change(s)", breaking_count)

        warnings = (
            [{"message": f"{breaking_count} breaking change(s) detected"}]
            if breaking_count > 0
            else []
        )

        return ProcessingResult(
            success=True,
            data={"changes": changes, "total": len(changes), "breaking": breaking_count},
            warnings=warnings,
        )
