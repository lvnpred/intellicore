from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class DiffRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    left:  Any = Field(..., description="Left (baseline) JSON document")
    right: Any = Field(..., description="Right (updated) JSON document")


class ValidateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    left:    Any = Field(..., description="JSON document to validate")
    schema_: Any = Field(..., alias="schema", description="JSON Schema to validate against")


class SchemaDiffRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    schema_:    Any = Field(..., alias="schema",    description="Baseline schema (v1)")
    new_schema: Any = Field(...,                     description="Updated schema (v2)")


class CoverageRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    left:    Any = Field(..., description="JSON document to measure coverage for")
    schema_: Any = Field(..., alias="schema", description="Expected schema shape")


class A2ADiffRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    left:  Any = Field(..., description="Baseline agent card (v1)")
    right: Any = Field(..., description="Updated agent card (v2)")
