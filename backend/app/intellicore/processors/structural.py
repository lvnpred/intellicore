from typing import Any
from ..processor import AbstractProcessor
from ..models import InputContext, ProcessingResult
from .._log import get_logger

logger = get_logger(__name__)


def _walk_coverage(data: Any, schema: Any, path: str = "") -> tuple[list, list, list]:
    covered, missing, extra = [], [], []

    if not isinstance(schema, dict) or schema.get("type") != "object":
        return covered, missing, extra
    if not isinstance(data, dict):
        return covered, missing, extra

    props = schema.get("properties", {})

    for key, sub_schema in props.items():
        child = f"{path}.{key}" if path else key
        if key in data:
            covered.append(child)
            c, m, e = _walk_coverage(data[key], sub_schema, child)
            covered.extend(c)
            missing.extend(m)
            extra.extend(e)
        else:
            missing.append(child)

    for key in data:
        child = f"{path}.{key}" if path else key
        if key not in props:
            extra.append(child)

    return covered, missing, extra


class StructuralCoverageProcessor(AbstractProcessor):

    def get_name(self) -> str:
        return "StructuralCoverageProcessor"

    def process(self, context: InputContext) -> ProcessingResult:
        if context.left is None or context.schema is None:
            logger.warning("structural_coverage requires both 'left' and 'schema'; one is None")
            return ProcessingResult(
                success=False,
                errors=[{"message": "'left' (data) and 'schema' are required for structural_coverage"}],
            )

        logger.debug("computing structural coverage")
        covered, missing, extra = _walk_coverage(context.left, context.schema)
        total = len(covered) + len(missing)
        coverage_pct = round(len(covered) / total * 100, 1) if total > 0 else 100.0

        logger.debug("coverage=%.1f%%  covered=%d  missing=%d  extra=%d",
                     coverage_pct, len(covered), len(missing), len(extra))
        if missing:
            logger.warning("%d schema path(s) not covered by JSON document", len(missing))
        if extra:
            logger.warning("%d extra path(s) in JSON not defined in schema", len(extra))

        warnings = []
        if missing:
            warnings.append({"message": f"{len(missing)} schema path(s) not covered by JSON"})
        if extra:
            warnings.append({"message": f"{len(extra)} extra path(s) in JSON not defined in schema"})

        return ProcessingResult(
            success=True,
            data={
                "covered": covered,
                "missing": missing,
                "extra": extra,
                "coverage_pct": coverage_pct,
                "total_schema_paths": total,
            },
            warnings=warnings,
        )
