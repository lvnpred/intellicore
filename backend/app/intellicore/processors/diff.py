from typing import Any
from ..processor import AbstractProcessor
from ..models import InputContext, ProcessingResult
from .._log import get_logger

logger = get_logger(__name__)


def _diff_structured(a: Any, b: Any, path: str = "") -> list[dict]:
    diffs = []

    if type(a) != type(b):
        diffs.append({
            "path": path or ".",
            "change": "TYPE_CHANGED",
            "old": a,
            "new": b,
            "old_type": type(a).__name__,
            "new_type": type(b).__name__,
        })
        return diffs

    if isinstance(a, dict):
        for key in sorted(set(a) | set(b)):
            child = f"{path}.{key}" if path else key
            if key not in a:
                diffs.append({"path": child, "change": "ADDED", "new": b[key]})
            elif key not in b:
                diffs.append({"path": child, "change": "REMOVED", "old": a[key]})
            else:
                diffs.extend(_diff_structured(a[key], b[key], child))

    elif isinstance(a, list):
        for i, (va, vb) in enumerate(zip(a, b)):
            diffs.extend(_diff_structured(va, vb, f"{path}[{i}]"))
        for i in range(len(b), len(a)):
            diffs.append({"path": f"{path}[{i}]", "change": "REMOVED", "old": a[i]})
        for i in range(len(a), len(b)):
            diffs.append({"path": f"{path}[{i}]", "change": "ADDED", "new": b[i]})

    else:
        if a != b:
            diffs.append({"path": path or ".", "change": "MODIFIED", "old": a, "new": b})

    return diffs


class DiffProcessor(AbstractProcessor):

    def get_name(self) -> str:
        return "DiffProcessor"

    def process(self, context: InputContext) -> ProcessingResult:
        if context.left is None or context.right is None:
            logger.warning("diff requires both 'left' and 'right'; one is None")
            return ProcessingResult(
                success=False,
                errors=[{"message": "Both 'left' and 'right' are required for diff"}],
            )

        logger.debug("diffing documents  left_keys=%d  right_keys=%d",
                     len(context.left), len(context.right))
        changes = _diff_structured(context.left, context.right)
        logger.debug("diff produced %d change(s)", len(changes))
        return ProcessingResult(
            success=True,
            data={"tree": changes, "count": len(changes)},
        )
