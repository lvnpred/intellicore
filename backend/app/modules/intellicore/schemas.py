from pydantic import BaseModel, ConfigDict, Field, field_validator


def _require_object(v: object, name: str) -> object:
    if v is None:
        raise ValueError(f"'{name}' must not be null; expected a JSON object")
    return v


class DiffRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    left: dict = Field(..., description="Left (baseline) JSON document")
    right: dict = Field(..., description="Right (updated) JSON document")

    @field_validator("left", "right", mode="before")
    @classmethod
    def must_be_object(cls, v: object, info) -> object:
        return _require_object(v, info.field_name)


class ValidateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    left: dict = Field(..., description="JSON document to validate")
    schema_: dict = Field(
        ..., alias="schema", description="JSON Schema to validate against"
    )

    @field_validator("left", "schema_", mode="before")
    @classmethod
    def must_be_object(cls, v: object, info) -> object:
        return _require_object(v, info.field_name)


class SchemaDiffRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    schema_: dict = Field(..., alias="schema", description="Baseline schema (v1)")
    new_schema: dict = Field(..., description="Updated schema (v2)")

    @field_validator("schema_", "new_schema", mode="before")
    @classmethod
    def must_be_object(cls, v: object, info) -> object:
        return _require_object(v, info.field_name)


class CoverageRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    left: dict = Field(..., description="JSON document to measure coverage for")
    schema_: dict = Field(..., alias="schema", description="Expected schema shape")

    @field_validator("left", "schema_", mode="before")
    @classmethod
    def must_be_object(cls, v: object, info) -> object:
        return _require_object(v, info.field_name)


class A2ADiffRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    left: dict = Field(..., description="Baseline agent card (v1)")
    right: dict = Field(..., description="Updated agent card (v2)")

    @field_validator("left", "right", mode="before")
    @classmethod
    def must_be_object(cls, v: object, info) -> object:
        return _require_object(v, info.field_name)
