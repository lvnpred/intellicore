import type {
  OperationResponse,
  DiffData, ValidateData, SchemaDiffData, CoverageData, A2AData,
} from '../types/api'

async function post<T>(path: string, body: unknown): Promise<OperationResponse<T>> {
  const res = await fetch(path, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }))
    throw new Error(err.detail ?? 'Request failed')
  }
  return res.json()
}

export const fetchDiff = (left: unknown, right: unknown) =>
  post<DiffData>('/api/intellicore/diff', { left, right })

export const fetchValidate = (left: unknown, schema: unknown) =>
  post<ValidateData>('/api/intellicore/validate', { left, schema })

export const fetchSchemaDiff = (schema: unknown, new_schema: unknown) =>
  post<SchemaDiffData>('/api/intellicore/schema-diff', { schema, new_schema })

export const fetchCoverage = (left: unknown, schema: unknown) =>
  post<CoverageData>('/api/intellicore/coverage', { left, schema })

export const fetchA2ADiff = (left: unknown, right: unknown) =>
  post<A2AData>('/api/intellicore/a2a-diff', { left, right })
