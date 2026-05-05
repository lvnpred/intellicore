"""
Compatibility shim — delegates to the new layered app structure.

Preferred start command:
    uvicorn app.main:app --reload --port 8000

Legacy (still works via this shim):
    uvicorn main:app --reload --port 8000
"""
from app.main import app  # noqa: F401
