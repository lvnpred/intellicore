export type ChangeType = 'ADDED' | 'REMOVED' | 'MODIFIED' | 'TYPE_CHANGED'

export interface DiffChange {
  path: string
  change: ChangeType
  old?: unknown
  new?: unknown
  old_type?: string
  new_type?: string
}

export interface SchemaDiffChange extends DiffChange {
  breaking: boolean
}

export interface ApiError {
  path: string
  key: string      // last key segment — used by UI to locate the line in the editor
  message: string
}

export interface ApiWarning {
  message: string
}

export interface OperationResponse<T> {
  success: boolean
  partial: boolean
  data: T
  errors: ApiError[]
  warnings: ApiWarning[]
  metadata: Record<string, unknown>
}

// ── per-operation data shapes ───────────────────────────────────────────────

export interface DiffData {
  tree: DiffChange[]
  count: number
}

export interface ValidateData {
  valid: boolean
  error_count: number
}

export interface SchemaDiffData {
  changes: SchemaDiffChange[]
  total: number
  breaking: number
}

export interface CoverageData {
  covered: string[]
  missing: string[]
  extra: string[]
  coverage_pct: number
  total_schema_paths: number
}

export interface SectionCounts {
  added: number
  removed: number
  updated: number
}

export interface A2ASection {
  added: unknown[]    // objects for keyed sections (skills/tools), strings for value sections (capabilities)
  removed: unknown[]
  updated: Array<{ id: string; changes: DiffChange[] }>
  counts: SectionCounts
}

export interface A2AData {
  summary: Record<string, SectionCounts>
  sections: Record<string, A2ASection>
  raw_diff: DiffChange[]
  total_changes: number
  has_breaking_changes: boolean
}
