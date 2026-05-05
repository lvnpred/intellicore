import { useState, useCallback } from 'react'
import JsonEditor, { type DecorationLine } from '../components/shared/JsonEditor'
import RunButton from '../components/shared/RunButton'
import CoverageResult from '../components/results/CoverageResult'
import { fetchCoverage } from '../api/client'
import type { OperationResponse, CoverageData } from '../types/api'
import { COVERAGE_DOC, COVERAGE_SCHEMA } from '../constants/samples'

function resolveCoverageDecorations(
  rawJson: string,
  covered: string[],
  extra: string[],
): { decorations: DecorationLine[]; lineMap: Record<string, number> } {
  const lines = rawJson.split('\n')
  const decorations: DecorationLine[] = []
  const lineMap: Record<string, number> = {}

  const resolve = (paths: string[], type: 'covered' | 'extra') => {
    for (const path of paths) {
      const key = path.split('.').pop()?.split('[')[0] ?? ''
      if (!key) continue
      const lineIndex = lines.findIndex(l => l.includes(`"${key}"`))
      if (lineIndex < 0) continue
      const line = lineIndex + 1
      lineMap[path] = line
      decorations.push({
        line,
        message: type === 'covered' ? `✓ Covered: ${path}` : `⚠ Extra (not in schema): ${path}`,
        type,
      })
    }
  }

  resolve(covered, 'covered')
  resolve(extra, 'extra')
  return { decorations, lineMap }
}

export default function StructuralCoverageTab() {
  const [docJson,     setDocJson]     = useState(COVERAGE_DOC)
  const [schemaJson,  setSchemaJson]  = useState(COVERAGE_SCHEMA)
  const [result,      setResult]      = useState<OperationResponse<CoverageData> | null>(null)
  const [decorations, setDecorations] = useState<DecorationLine[]>([])
  const [lineMap,     setLineMap]     = useState<Record<string, number>>({})
  const [loading,     setLoading]     = useState(false)
  const [error,       setError]       = useState<string | null>(null)

  const handleDocChange = useCallback((v: string) => {
    setDocJson(v)
    setDecorations([])
    setLineMap({})
  }, [])

  const handleRun = useCallback(async () => {
    setError(null)
    let doc: unknown, schema: unknown
    try { doc = JSON.parse(docJson) } catch { setError('JSON document is invalid'); return }
    try { schema = JSON.parse(schemaJson) } catch { setError('JSON Schema is invalid'); return }

    setLoading(true)
    try {
      const res = await fetchCoverage(doc, schema)
      setResult(res)
      const { decorations: d, lineMap: m } = resolveCoverageDecorations(
        docJson, res.data.covered, res.data.extra,
      )
      setDecorations(d)
      setLineMap(m)
    } catch (e: unknown) {
      setError((e as Error).message)
    } finally {
      setLoading(false)
    }
  }, [docJson, schemaJson])

  return (
    <div className="flex flex-col gap-5">
      <div>
        <h2 className="text-lg font-bold text-white">Structural Coverage</h2>
        <p className="text-sm text-gray-400 mt-1">
          Show which schema paths are covered by the document, which are missing, and which fields are outside the schema.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <JsonEditor
          label="JSON Document"
          value={docJson}
          onChange={handleDocChange}
          decorations={decorations}
        />
        <JsonEditor label="JSON Schema" value={schemaJson} onChange={setSchemaJson} />
      </div>

      <div className="flex items-center gap-4">
        <RunButton label="Check Coverage" loading={loading} onClick={handleRun} />
        {error && <span className="text-sm text-red-400">{error}</span>}
      </div>

      {result && <CoverageResult result={result} lineMap={lineMap} />}
    </div>
  )
}
