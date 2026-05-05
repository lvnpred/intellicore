from typing import Any
from ..processor import AbstractProcessor
from ..models import InputContext, ProcessingResult
from .diff import _diff_structured
from .._log import get_logger

logger = get_logger(__name__)

# Sections compared by an identity key (list of objects)
_KEYED_SECTIONS: dict[str, str] = {
    "skills": "id",
    "tools": "id",
    "actions": "id",
}

# Sections compared by primitive value (list of strings/numbers)
_VALUE_SECTIONS = {"capabilities", "permissions", "tags"}


def _diff_keyed_list(old_list: list, new_list: list, key: str) -> dict:
    old_map = {item[key]: item for item in old_list if isinstance(item, dict) and key in item}
    new_map = {item[key]: item for item in new_list if isinstance(item, dict) and key in item}

    added = [item for k, item in new_map.items() if k not in old_map]
    removed = [item for k, item in old_map.items() if k not in new_map]
    updated = [
        {"id": k, "changes": _diff_structured(old_map[k], new_map[k])}
        for k in old_map
        if k in new_map and old_map[k] != new_map[k]
    ]

    return {
        "added": added,
        "removed": removed,
        "updated": updated,
        "counts": {"added": len(added), "removed": len(removed), "updated": len(updated)},
    }


def _diff_value_list(old_list: list, new_list: list) -> dict:
    old_set, new_set = set(old_list), set(new_list)
    added = sorted(new_set - old_set)
    removed = sorted(old_set - new_set)
    return {
        "added": list(added),
        "removed": list(removed),
        "updated": [],
        "counts": {"added": len(added), "removed": len(removed), "updated": 0},
    }


class A2ACardDiffProcessor(AbstractProcessor):

    def get_name(self) -> str:
        return "A2ACardDiffProcessor"

    def process(self, context: InputContext) -> ProcessingResult:
        if context.left is None or context.right is None:
            logger.warning("a2a_diff requires both 'left' and 'right'; one is None")
            return ProcessingResult(
                success=False,
                errors=[{"message": "Both 'left' and 'right' agent cards are required for a2a_diff"}],
            )

        left, right = context.left, context.right
        logger.debug("comparing agent cards  left=%s  right=%s",
                     left.get("name"), right.get("name"))

        summary: dict[str, Any] = {}
        sections: dict[str, Any] = {}

        for section, key_field in _KEYED_SECTIONS.items():
            old_val = left.get(section, [])
            new_val = right.get(section, [])
            if old_val or new_val:
                r = _diff_keyed_list(old_val, new_val, key_field)
                summary[section] = r["counts"]
                sections[section] = r
                logger.debug("section '%s': +%d -%d ~%d",
                             section, r["counts"]["added"],
                             r["counts"]["removed"], r["counts"]["updated"])

        for section in _VALUE_SECTIONS:
            old_val = left.get(section, [])
            new_val = right.get(section, [])
            if old_val or new_val:
                r = _diff_value_list(old_val, new_val)
                summary[section] = r["counts"]
                sections[section] = r

        raw_diff = _diff_structured(left, right)
        has_breaking = any(c["change"] in ("REMOVED", "TYPE_CHANGED") for c in raw_diff)

        if has_breaking:
            logger.warning("breaking changes detected in agent card '%s'", left.get("name"))

        warnings = (
            [{"message": "Breaking changes detected in agent card"}] if has_breaking else []
        )

        return ProcessingResult(
            success=True,
            data={
                "summary": summary,
                "sections": sections,
                "raw_diff": raw_diff,
                "total_changes": len(raw_diff),
                "has_breaking_changes": has_breaking,
            },
            warnings=warnings,
        )
