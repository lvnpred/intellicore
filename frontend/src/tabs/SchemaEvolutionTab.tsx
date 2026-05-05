import { useState, useCallback } from 'react'
import JsonEditor from '../components/shared/JsonEditor'
import RunButton from '../components/shared/RunButton'
import SchemaDiffResult from '../components/results/SchemaDiffResult'
import { fetchSchemaDiff } from '../api/client'
import type { OperationResponse, SchemaDiffData } from '../types/api'
import { SCHEMA_V1, SCHEMA_V2 } from '../constants/samples'

export default function SchemaEvolutionTab() {
  const [v1Json,  setV1Json]  = useState(SCHEMA_V1)
  const [v2Json,  setV2Json]  = useState(SCHEMA_V2)
  const [result,  setResult]  = useState<OperationResponse<SchemaDiffData> | null>(null)
  const [loading, setLoading] = useState(false)
  const [error,   setError]   = useState<string | null>(null)

  const handleRun = useCallback(async () => {
    setError(null)
    let v1: unknown, v2: unknown
    try { v1 = JSON.parse(v1Json) } catch { setError('Schema v1 is invalid JSON'); return }
    try { v2 = JSON.parse(v2Json) } catch { setError('Schema v2 is invalid JSON'); return }

    setLoading(true)
    try {
      setResult(await fetchSchemaDiff(v1, v2))
    } catch (e: unknown) {
      setError((e as Error).message)
    } finally {
      setLoading(false)
    }
  }, [v1Json, v2Json])

  return (
    <div className="flex flex-col gap-5">
      <div>
        <h2 className="text-lg font-bold text-white">Schema Evolution Diff</h2>
        <p className="text-sm text-gray-400 mt-1">
          Compare two schema versions side by side. Breaking changes (removed fields, type changes) are flagged in red.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <JsonEditor label="Schema v1 (baseline)" value={v1Json} onChange={setV1Json} />
        <JsonEditor label="Schema v2 (new)"      value={v2Json} onChange={setV2Json} />
      </div>

      <div className="flex items-center gap-4">
        <RunButton label="Compare Schemas" loading={loading} onClick={handleRun} />
        {error && <span className="text-sm text-red-400">{error}</span>}
      </div>

      {result && <SchemaDiffResult result={result} originalJson={v1Json} modifiedJson={v2Json} />}
    </div>
  )
}
