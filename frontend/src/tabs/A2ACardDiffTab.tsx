import { useState, useCallback } from 'react'
import JsonEditor from '../components/shared/JsonEditor'
import RunButton from '../components/shared/RunButton'
import A2AAnnotatedView from '../components/results/A2AAnnotatedView'
import { fetchA2ADiff } from '../api/client'
import type { OperationResponse, A2AData } from '../types/api'
import { A2A_CARD_V1, A2A_CARD_V2 } from '../constants/samples'

export default function A2ACardDiffTab() {
  const [v1Json,  setV1Json]  = useState(A2A_CARD_V1)
  const [v2Json,  setV2Json]  = useState(A2A_CARD_V2)
  const [result,  setResult]  = useState<OperationResponse<A2AData> | null>(null)
  const [loading, setLoading] = useState(false)
  const [error,   setError]   = useState<string | null>(null)

  const handleRun = useCallback(async () => {
    setError(null)
    let v1: unknown, v2: unknown
    try { v1 = JSON.parse(v1Json) } catch { setError('Card v1 is invalid JSON'); return }
    try { v2 = JSON.parse(v2Json) } catch { setError('Card v2 is invalid JSON'); return }

    setLoading(true)
    try {
      setResult(await fetchA2ADiff(v1, v2))
    } catch (e: unknown) {
      setError((e as Error).message)
    } finally {
      setLoading(false)
    }
  }, [v1Json, v2Json])

  return (
    <div className="flex flex-col gap-5">
      <div>
        <h2 className="text-lg font-bold text-white">A2A Agent Card Diff</h2>
        <p className="text-sm text-gray-400 mt-1">
          Paste two agent card versions. The result shows the v2 card as a form —
          <span className="text-green-400"> added</span> sections in green,
          <span className="text-red-400"> removed</span> in red,
          <span className="text-amber-400"> modified</span> in amber.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <JsonEditor label="Agent Card v1 (baseline)" value={v1Json} onChange={setV1Json} />
        <JsonEditor label="Agent Card v2 (new)"      value={v2Json} onChange={setV2Json} />
      </div>

      <div className="flex items-center gap-4">
        <RunButton label="Compare Cards" loading={loading} onClick={handleRun} />
        {error && <span className="text-sm text-red-400">{error}</span>}
      </div>

      {result && <A2AAnnotatedView result={result} v2Json={v2Json} />}
    </div>
  )
}
