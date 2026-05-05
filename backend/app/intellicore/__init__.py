import logging

# Library-level NullHandler: keeps logs silent until the application configures logging.
# Callers opt in via intellicore._log.configure() or their own logging setup.
logging.getLogger(__name__).addHandler(logging.NullHandler())

from .core import IntelliCore
from .models import InputContext, ProcessingResult
from .processors import (
    DiffProcessor,
    ValidationProcessor,
    SchemaDiffProcessor,
    StructuralCoverageProcessor,
    A2ACardDiffProcessor,
)

__all__ = ["IntelliCore", "InputContext", "ProcessingResult", "build_default_core"]


def build_default_core() -> IntelliCore:
    registry = {
        "DiffProcessor": DiffProcessor(),
        "ValidationProcessor": ValidationProcessor(),
        "SchemaDiffProcessor": SchemaDiffProcessor(),
        "StructuralCoverageProcessor": StructuralCoverageProcessor(),
        "A2ACardDiffProcessor": A2ACardDiffProcessor(),
    }
    return IntelliCore(registry)
