# IntelliCore — JSON Intelligence Platform

A full-stack JSON diff, validation, schema evolution, and agent card comparison platform.
The engine (`app/intellicore/`) is a pure-Python library exposed via a layered FastAPI backend.
Frontend is React + TypeScript with Monaco Editor for JSON editing and VS Code-style diff views.

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Architecture](#2-architecture)
3. [File Structure](#3-file-structure)
4. [IntelliCore Engine](#4-intellicore-engine)
5. [Backend (FastAPI)](#5-backend-fastapi)
6. [Frontend (React)](#6-frontend-react)
7. [Use Cases](#7-use-cases)
8. [Libraries & Dependencies](#8-libraries--dependencies)
9. [API Reference](#9-api-reference)
10. [Data Flow](#10-data-flow)
11. [Design Decisions](#11-design-decisions)
12. [Running the Project](#12-running-the-project)
13. [Running Tests](#13-running-tests)

---

## 1. Project Overview

IntelliCore started as a single-file CLI (`json_diff.py`) for JSON comparison and schema
validation. It was incrementally refactored into a plugin-based orchestration engine, then
wrapped in a layered FastAPI backend and React frontend. The engine is now fully consolidated
inside the backend application as `app/intellicore/`, and all five operations are served
through a single unified HTTP module (`app/modules/intellicore/`).

### Four use cases supported

| # | Use Case | What it does |
|---|----------|-----------|
| UC1 | **Validation Diff** | Validates a JSON document against a JSON Schema. Returns structured errors with exact paths — missing required fields, type mismatches, enum violations, pattern/range failures. |
| UC2 | **Schema Evolution Diff** | Compares two versions of a JSON Schema. Classifies every change as breaking (field removed, type changed) or non-breaking (field added). Emits warnings on breaking changes. |
| UC3 | **Structural Coverage** | Maps a JSON document against its schema shape. Reports covered paths, schema paths missing from the document, and extra document keys not defined in the schema — with a coverage percentage. |
| UC4 | **A2A Agent Card Diff** | Compares two agent card JSON objects. Handles skills/tools/actions by identity key (`id`), capabilities/tags/permissions by value set. Returns per-section add/remove/update counts alongside a full raw diff. |

---

## 2. Architecture

```
┌──────────────────────────────────────────────────────────┐
│  Browser  (http://localhost:5173)                        │
│                                                          │
│  React + TypeScript + Tailwind CSS                       │
│  Monaco Editor (JSON editing + VS Code diff view)        │
└──────────────────┬───────────────────────────────────────┘
                   │  HTTP POST /api/intellicore/*  (Vite proxy → 8000)
┌──────────────────▼───────────────────────────────────────┐
│  FastAPI  (http://127.0.0.1:8000)                        │
│                                                          │
│  app/modules/intellicore/api.py    ← routing layer       │
│  app/modules/intellicore/service.py ← business logic     │
│  app/modules/intellicore/schemas.py ← request models     │
└──────────────────┬───────────────────────────────────────┘
                   │  IntelliCoreService._execute()
┌──────────────────▼───────────────────────────────────────┐
│  app/intellicore/  (engine — pure Python, no HTTP)       │
│                                                          │
│  IntelliCore.execute(InputContext) → ProcessingResult    │
│                                                          │
│  Orchestrator  ──►  PIPELINES registry                   │
│                          │                               │
│              ┌───────────┼────────────┐                │
│              ↓           ↓              ↓                │
│       DiffProcessor  ValidationProcessor  ...            │
└──────────────────────────────────────────────────────────┘
```

## 3. File Structure

```
zed_project/
│
├── backend/
│   ├── main.py                        Shim: from app.main import app
│   ├── requirements.txt               Python dependencies
│   ├── .env.example                   Environment variable template
│   ├── tests/
│   │   └── test_intellicore.py        47 unittest cases across all 4 use cases
│   └── app/
│       ├── main.py                    FastAPI app — lifespan, CORS, global exception handlers
│       ├── constants/
│       │   └── settings.py            AppSettings (pydantic-settings, reads .env)
│       ├── configs/
│       │   └── log_config.py          loguru setup + _InterceptHandler
│       ├── errors/
│       │   └── error.py               AppError, ServiceError, NotFoundError
│       ├── modules/
│       │   ├── __init__.py            all_routers = [intellicore_router]
│       │   ├── core_dep.py            get_core() singleton via FastAPI Depends
│       │   └── intellicore/           Unified HTTP module for all 5 operations
│       │       ├── schemas.py         All 5 Pydantic request models
│       │       ├── service.py         IntelliCoreService
│       │       └── api.py             APIRouter prefix=/intellicore, 5 POST endpoints
│       └── intellicore/               Engine — pure Python, no HTTP
│           ├── __init__.py            build_default_core(), InputContext, ProcessingResult
│           ├── _log.py                get_logger()
│           ├── models.py              InputContext and ProcessingResult dataclasses
│           ├── processor.py           AbstractProcessor ABC
│           ├── pipelines.py           PIPELINES registry
│           ├── core.py                IntelliCore orchestrator
│           └── processors/
│               ├── diff.py
│               ├── validate.py
│               ├── schema_diff.py
│               ├── structural.py
│               └── a2a.py
│
├── frontend/
│   ├── index.html
│   ├── package.json
│   ├── vite.config.ts
│   ├── tailwind.config.js
│   ├── postcss.config.js
│   ├── tsconfig.json
│   └── src/
│       ├── main.tsx
│       ├── index.css
│       ├── App.tsx
│       ├── types/api.ts
│       ├── api/client.ts
│       ├── constants/samples.ts
│       ├── components/shared/
│       │   ├── JsonEditor.tsx
│       │   ├── DiffEditorPanel.tsx
│       │   └── RunButton.tsx
│       ├── components/results/
│       │   ├── ValidationResult.tsx
│       │   ├── SchemaDiffResult.tsx
│       │   ├── CoverageResult.tsx
│       │   └── A2AResult.tsx
│       └── tabs/
│           ├── ValidationTab.tsx
│           ├── SchemaEvolutionTab.tsx
│           ├── StructuralCoverageTab.tsx
│           └── A2ACardDiffTab.tsx
│
├── json_diff.py                       Original legacy CLI (preserved)
└── SOLUTION.md                        This file
```

## 12. Running the Project

### Backend

```bash
cd backend
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env
.venv/bin/uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

### Both together

```
Terminal 1:  cd backend  && .venv/bin/uvicorn app.main:app --reload --port 8000
Terminal 2:  cd frontend && npm run dev
Browser:     http://localhost:5173
```

## 13. Running Tests

```bash
cd backend
source .venv/bin/activate
python3 -m unittest tests/test_intellicore.py -v
```
