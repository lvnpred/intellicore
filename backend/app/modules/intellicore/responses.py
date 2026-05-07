from __future__ import annotations

from typing import Any, Generic, Optional, TypeVar
from pydantic import BaseModel

T = TypeVar("T")


class ApiError(BaseModel):
    path: Optional[str] = None
    key: Optional[str] = None
    message: str


class ApiWarning(BaseModel):
    message: str


class OperationResponse(BaseModel, Generic[T]):
    success: bool
    partial: bool = False
    data: T
    errors: list[ApiError] = []
    warnings: list[ApiWarning] = []
    metadata: dict[str, Any] = {}


# ── /diff ─────────────────────────────────────────────────────────────────────

class DiffChange(BaseModel):
    path: str
    change: str  # ADDED | REMOVED | MODIFIED | TYPE_CHANGED
    old: Optional[Any] = None
    new: Optional[Any] = None
    old_type: Optional[str] = None
    new_type: Optional[str] = None


class DiffData(BaseModel):
    tree: list[DiffChange]
    count: int


DiffResponse = OperationResponse[DiffData]


# ── /validate ─────────────────────────────────────────────────────────────────

class ValidateData(BaseModel):
    valid: bool
    error_count: int


ValidateResponse = OperationResponse[ValidateData]


# ── /schema-diff ──────────────────────────────────────────────────────────────

class SchemaDiffChange(BaseModel):
    path: str
    change: str
    old: Optional[Any] = None
    new: Optional[Any] = None
    old_type: Optional[str] = None
    new_type: Optional[str] = None
    breaking: bool


class SchemaDiffData(BaseModel):
    changes: list[SchemaDiffChange]
    total: int
    breaking: int


SchemaDiffResponse = OperationResponse[SchemaDiffData]


# ── /coverage ─────────────────────────────────────────────────────────────────

class CoverageData(BaseModel):
    covered: list[str]
    missing: list[str]
    extra: list[str]
    coverage_pct: float
    total_schema_paths: int


CoverageResponse = OperationResponse[CoverageData]


# ── /a2a-diff ─────────────────────────────────────────────────────────────────

class SectionCounts(BaseModel):
    added: int
    removed: int
    updated: int


class UpdatedItem(BaseModel):
    id: Any
    changes: list[DiffChange]


class A2ASection(BaseModel):
    added: list[Any]
    removed: list[Any]
    updated: list[UpdatedItem]
    counts: SectionCounts


class A2AData(BaseModel):
    summary: dict[str, SectionCounts]
    sections: dict[str, A2ASection]
    raw_diff: list[DiffChange]
    total_changes: int
    has_breaking_changes: bool


A2AResponse = OperationResponse[A2AData]
