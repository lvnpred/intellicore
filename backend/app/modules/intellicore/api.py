from fastapi import APIRouter, Depends, HTTPException, status

from app.errors.error import ServiceError
from app.intellicore import IntelliCore

from ..core_dep import get_core
from .responses import A2AResponse, CoverageResponse, DiffResponse, SchemaDiffResponse, ValidateResponse
from .schemas import A2ADiffRequest, CoverageRequest, DiffRequest, SchemaDiffRequest, ValidateRequest
from .service import IntelliCoreService

router = APIRouter(prefix="/intellicore", tags=["IntelliCore"])


def _svc(core: IntelliCore = Depends(get_core)) -> IntelliCoreService:
    return IntelliCoreService(core)


def _raise(exc: ServiceError) -> None:
    raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=exc.message)


_422 = {422: {"description": "Invalid input — all fields must be non-null JSON objects"}}


@router.post("/diff", status_code=status.HTTP_200_OK, responses=_422, response_model=DiffResponse)
async def diff(req: DiffRequest, svc: IntelliCoreService = Depends(_svc)) -> DiffResponse:
    """Compare two JSON documents and return a structured change list."""
    try:
        return DiffResponse.model_validate(svc.diff(req.left, req.right))
    except ServiceError as exc:
        _raise(exc)


@router.post("/validate", status_code=status.HTTP_200_OK, responses=_422, response_model=ValidateResponse)
async def validate(req: ValidateRequest, svc: IntelliCoreService = Depends(_svc)) -> ValidateResponse:
    """Validate a JSON document against a JSON Schema."""
    try:
        return ValidateResponse.model_validate(svc.validate(req.left, req.schema_))
    except ServiceError as exc:
        _raise(exc)


@router.post("/schema-diff", status_code=status.HTTP_200_OK, responses=_422, response_model=SchemaDiffResponse)
async def schema_diff(req: SchemaDiffRequest, svc: IntelliCoreService = Depends(_svc)) -> SchemaDiffResponse:
    """Compare two schema versions; flag breaking vs non-breaking changes."""
    try:
        return SchemaDiffResponse.model_validate(svc.schema_diff(req.schema_, req.new_schema))
    except ServiceError as exc:
        _raise(exc)


@router.post("/coverage", status_code=status.HTTP_200_OK, responses=_422, response_model=CoverageResponse)
async def coverage(req: CoverageRequest, svc: IntelliCoreService = Depends(_svc)) -> CoverageResponse:
    """Report which schema paths are covered, missing, or extra in the document."""
    try:
        return CoverageResponse.model_validate(svc.coverage(req.left, req.schema_))
    except ServiceError as exc:
        _raise(exc)


@router.post("/a2a-diff", status_code=status.HTTP_200_OK, responses=_422, response_model=A2AResponse)
async def a2a_diff(req: A2ADiffRequest, svc: IntelliCoreService = Depends(_svc)) -> A2AResponse:
    """Compare two A2A agent cards; diff skills/tools by id, capabilities by value."""
    try:
        return A2AResponse.model_validate(svc.a2a_diff(req.left, req.right))
    except ServiceError as exc:
        _raise(exc)
