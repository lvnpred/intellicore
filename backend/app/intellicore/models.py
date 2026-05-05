from dataclasses import dataclass, field
from typing import Any, Optional


@dataclass
class InputContext:
    operation: str

    left: Optional[dict] = None
    right: Optional[dict] = None

    schema: Optional[dict] = None
    new_schema: Optional[dict] = None

    options: dict = field(default_factory=dict)
    metadata: dict = field(default_factory=dict)


@dataclass
class ProcessingResult:
    success: bool
    partial: bool = False

    data: dict = field(default_factory=dict)

    errors: list = field(default_factory=list)
    warnings: list = field(default_factory=list)

    metadata: dict = field(default_factory=dict)
