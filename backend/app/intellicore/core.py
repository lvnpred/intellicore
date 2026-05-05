import time

from ._log import get_logger
from .models import InputContext, ProcessingResult
from .pipelines import PIPELINES
from .processor import AbstractProcessor

logger = get_logger(__name__)


class IntelliCore:
    def __init__(self, registry: dict[str, AbstractProcessor]):
        self._registry = registry

    def execute(self, context: InputContext) -> ProcessingResult:
        pipeline = PIPELINES.get(context.operation)
        if not pipeline:
            logger.error(
                "unsupported operation '%s' (valid: %s)",
                context.operation,
                list(PIPELINES),
            )
            raise ValueError(
                f"Unsupported operation: '{context.operation}'. Valid: {list(PIPELINES)}"
            )

        logger.debug("starting op=%s  pipeline=%s", context.operation, pipeline)
        t0 = time.monotonic()

        final = ProcessingResult(success=True)

        for step in pipeline:
            if step not in self._registry:
                logger.error("processor '%s' not found in registry", step)
                raise KeyError(f"Processor '{step}' not found in registry")

            logger.debug("running %s", step)
            result = self._registry[step].process(context)

            if not result.success:
                logger.warning("%s failed with %d error(s)", step, len(result.errors))
                final.success = False
                final.errors.extend(result.errors)

            if result.partial:
                logger.warning("%s returned a partial result ok", step)
                final.partial = True

            if result.warnings:
                logger.debug("%s emitted %d warning(s)", step, len(result.warnings))

            final.data.update(result.data)
            final.warnings.extend(result.warnings)
            final.metadata.update(result.metadata)

        elapsed = time.monotonic() - t0
        logger.debug(
            "op=%s finished in %.3fs  success=%s  errors=%d  warnings=%d",
            context.operation,
            elapsed,
            final.success,
            len(final.errors),
            len(final.warnings),
        )
        return final
