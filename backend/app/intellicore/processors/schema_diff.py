from ..processor import AbstractProcessor
from ..models import InputContext, ProcessingResult
from .diff import _diff_structured
from .._log import get_logger

logger = get_logger(__name__)

_BREAKING_CHANGES = {"REMOVED", "TYPE_CHANGED"}


def _is_breaking(change: dict) -> bool:
    if change["change"] in _BREAKING_CHANGES:
        return True
    # Modifying a schema's "type" field is always a breaking change
    if change["change"] == "MODIFIED" and change["path"].endswith(".type"):
        return True
    return False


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

        logger.debug("comparing schemas")
        raw = _diff_structured(context.schema, context.new_schema)
        changes = [{**c, "breaking": _is_breaking(c)} for c in raw]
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
