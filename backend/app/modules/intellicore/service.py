from dataclasses import asdict
from typing import Any

from loguru import logger

from app.errors.error import ServiceError
from app.intellicore import InputContext, IntelliCore


class IntelliCoreService:
    def __init__(self, core: IntelliCore) -> None:
        self._core = core

    def _execute(self, operation: str, **kwargs) -> dict:
        try:
            result = self._core.execute(InputContext(operation=operation, **kwargs))
            return asdict(result)
        except Exception as exc:
            raise ServiceError(f"{operation} failed: {exc}") from exc

    def diff(self, left: Any, right: Any) -> dict:
        logger.info("diff: left_keys={} right_keys={}", len(left or {}), len(right or {}))
        result = self._execute("diff", left=left, right=right)
        logger.debug("diff: {} change(s)", result.get("data", {}).get("count", 0))
        return result

    def validate(self, left: Any, schema: Any) -> dict:
        logger.info("validate: running schema validation")
        result = self._execute("validate", left=left, schema=schema)
        data = result.get("data", {})
        status_str = "valid" if data.get("valid") else f"{data.get('error_count', 0)} error(s)"
        logger.info("validate: {}", status_str)
        return result

    def schema_diff(self, schema: Any, new_schema: Any) -> dict:
        logger.info("schema-diff: comparing schema versions")
        result = self._execute("schema_diff", schema=schema, new_schema=new_schema)
        data = result.get("data", {})
        logger.info("schema-diff: {} change(s), {} breaking", data.get("total", 0), data.get("breaking", 0))
        return result

    def coverage(self, left: Any, schema: Any) -> dict:
        logger.info("coverage: computing structural coverage")
        result = self._execute("structural_coverage", left=left, schema=schema)
        data = result.get("data", {})
        logger.info(
            "coverage: {:.1f}%  missing={}  extra={}",
            data.get("coverage_pct", 0),
            len(data.get("missing", [])),
            len(data.get("extra", [])),
        )
        return result

    def a2a_diff(self, left: Any, right: Any) -> dict:
        logger.info("a2a-diff: comparing agent cards")
        result = self._execute("a2a_diff", left=left, right=right)
        data = result.get("data", {})
        logger.info(
            "a2a-diff: {} change(s)  breaking={}",
            data.get("total_changes", 0),
            data.get("has_breaking_changes", False),
        )
        return result
