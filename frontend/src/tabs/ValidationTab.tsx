import { useState, useCallback } from 'react'
import JsonEditor, { type DecorationLine } from '../components/shared/JsonEditor'
import RunButton from '../components/shared/RunButton'
import ValidationResult from '../components/results/ValidationResult'
import { fetchValidate } from '../api/client'
import type { ApiError, OperationResponse, ValidateData } from '../types/api'
import { VALIDATION_DOC, VALIDATION_SCHEMA } from '../constants/samples'

function resolveErrorLines(rawJson: string, errors: ApiError[]): DecorationLine[] {
  const lines = rawJson.split('\n')
  return errors.flatMap(err => {
    if (!err.key) return []
    const lineIndex = lines.findIndex(l => l.includes(`"${err.key}"`))
    if (lineIndex < 0) return []
    return [{ line: lineIndex + 1, message: err.message, type: 'error' as const }]
  })
}

function buildLineMap(rawJson: string, errors: ApiError[]): Record<string, number> {
  const lines = rawJson.split('\n')
  const map: Record<string, number> = {}
  for (const err of errors) {
    if (!err.key) continue
    const lineIndex = lines.findIndex(l => l.includes(`"${err.key}"`))
    if (lineIndex >= 0) map[err.path] = lineIndex + 1
  }
  return map
}

export default function ValidationTab() {
  const [docJson,    setDocJson]    = useState(VALIDATION_DOC)
  const [schemaJson, setSchemaJson] = useState(VALIDATION_SCHEMA)
  const [result,     setResult]     = useState<OperationResponse<ValidateData> | null>(null)
  const [errorLines, setErrorLines] = useState<DecorationLine[]>([])
  const [lineMap,    setLineMap]    = useState<Record<string, number>>({})
  const [loading,    setLoading]    = useState(false)
  const [error,      setError]      = useState<string | null>(null)

  const handleDocChange = useCallback((v: string) => {
    setDocJson(v)
    setErrorLines([])   // clear highlights when the user edits
    setLineMap({})
  }, [])

  const handleRun = useCallback(async () => {
    setError(null)
    let doc: unknown, schema: unknown
    try { doc = JSON.parse(docJson) } catch { setError('JSON document is invalid'); return }
    try { schema = JSON.parse(schemaJson) } catch { setError('JSON Schema is invalid'); return }

    setLoading(true)
    try {
      const res = await fetchValidate(doc, schema)
      setResult(res)
      setErrorLines(resolveErrorLines(docJson, res.errors))
      setLineMap(buildLineMap(docJson, res.errors))
    } catch (e: unknown) {
      setError((e as Error).message)
    } finally {
      setLoading(false)
    }
  }, [docJson, schemaJson])

  return (
    <div className="flex flex-col gap-5">
      <div>
        <h2 className="text-lg font-bold text-white">Validation Diff</h2>
        <p className="text-sm text-gray-400 mt-1">
          Validate a JSON document against its schema. Surfaces missing required fields, type mismatches, enum violations, and more.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <JsonEditor
          label="JSON Document"
          value={docJson}
          onChange={handleDocChange}
          decorations={errorLines}
        />
        <JsonEditor label="JSON Schema" value={schemaJson} onChange={setSchemaJson} />
      </div>

      <div className="flex items-center gap-4">
        <RunButton label="Validate" loading={loading} onClick={handleRun} />
        {error && <span className="text-sm text-red-400">{error}</span>}
      </div>

      {result && <ValidationResult result={result} lineMap={lineMap} />}
    </div>
  )
}
