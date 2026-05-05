from fastapi import APIRouter, Depends, HTTPException, status

from app.errors.error import ServiceError
from app.intellicore import IntelliCore

from ..core_dep import get_core
from .schemas import A2ADiffRequest, CoverageRequest, DiffRequest, SchemaDiffRequest, ValidateRequest
from .service import IntelliCoreService

router = APIRouter(prefix="/intellicore", tags=["IntelliCore"])


def _svc(core: IntelliCore = Depends(get_core)) -> IntelliCoreService:
    return IntelliCoreService(core)


def _raise(exc: ServiceError) -> None:
    raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=exc.message)


@router.post("/diff", status_code=status.HTTP_200_OK)
async def diff(req: DiffRequest, svc: IntelliCoreService = Depends(_svc)) -> dict:
    """Compare two JSON documents and return a structured change list."""
    try:
        return svc.diff(req.left, req.right)
    except ServiceError as exc:
        _raise(exc)


@router.post("/validate", status_code=status.HTTP_200_OK)
async def validate(req: ValidateRequest, svc: IntelliCoreService = Depends(_svc)) -> dict:
    """Validate a JSON document against a JSON Schema."""
    try:
        return svc.validate(req.left, req.schema_)
    except ServiceError as exc:
        _raise(exc)


@router.post("/schema-diff", status_code=status.HTTP_200_OK)
async def schema_diff(req: SchemaDiffRequest, svc: IntelliCoreService = Depends(_svc)) -> dict:
    """Compare two schema versions; flag breaking vs non-breaking changes."""
    try:
        return svc.schema_diff(req.schema_, req.new_schema)
    except ServiceError as exc:
        _raise(exc)


@router.post("/coverage", status_code=status.HTTP_200_OK)
async def coverage(req: CoverageRequest, svc: IntelliCoreService = Depends(_svc)) -> dict:
    """Report which schema paths are covered, missing, or extra in the document."""
    try:
        return svc.coverage(req.left, req.schema_)
    except ServiceError as exc:
        _raise(exc)


@router.post("/a2a-diff", status_code=status.HTTP_200_OK)
async def a2a_diff(req: A2ADiffRequest, svc: IntelliCoreService = Depends(_svc)) -> dict:
    """Compare two A2A agent cards; diff skills/tools by id, capabilities by value."""
    try:
        return svc.a2a_diff(req.left, req.right)
    except ServiceError as exc:
        _raise(exc)
