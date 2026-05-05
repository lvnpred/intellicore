# Backend API & UI Contracts

How data moves between the React frontend and the FastAPI backend.

## Overview

All endpoints are under `/api/intellicore/`:

- `POST /api/intellicore/diff`
- `POST /api/intellicore/validate`
- `POST /api/intellicore/schema-diff`
- `POST /api/intellicore/coverage`
- `POST /api/intellicore/a2a-diff`

## Shared Response Envelope

```json
{
  "success":  true,
  "partial":  false,
  "data":     {},
  "errors":   [{"path": "string", "key": "string", "message": "string"}],
  "warnings": [{"message": "string"}],
  "metadata": {}
}
```

## Porting to ZCRegistry

Copy these three directories into any FastAPI app:

```
backend/app/modules/intellicore/   (api.py, service.py, schemas.py)
backend/app/modules/core_dep.py
backend/app/intellicore/           (engine — no HTTP deps)
```

Then register:

```python
from app.modules.intellicore.api import router as intellicore_router
app.include_router(intellicore_router, prefix="/api")
```
