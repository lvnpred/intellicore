import type { OperationResponse, SchemaDiffData, SchemaDiffChange } from '../../types/api'
import DiffEditorPanel from '../shared/DiffEditorPanel'

const CHANGE_STYLES: Record<string, { row: string; badge: string; symbol: string }> = {
  ADDED:        { row: 'bg-green-950/50 border-green-900',  badge: 'bg-green-800 text-green-200',  symbol: '+' },
  REMOVED:      { row: 'bg-red-950/50 border-red-900',     badge: 'bg-red-800 text-red-200',      symbol: '−' },
  MODIFIED:     { row: 'bg-amber-950/50 border-amber-900', badge: 'bg-amber-800 text-amber-200',  symbol: '~' },
  TYPE_CHANGED: { row: 'bg-orange-950/50 border-orange-900',badge:'bg-orange-800 text-orange-200',symbol: '≠' },
}

function ChangeRow({ c }: { c: SchemaDiffChange }) {
  const style = CHANGE_STYLES[c.change] ?? CHANGE_STYLES.MODIFIED
  return (
    <div className={`flex items-start gap-3 px-3 py-2.5 rounded-lg border ${style.row}`}>
      <span className={`shrink-0 w-6 h-6 flex items-center justify-center rounded text-xs font-bold ${style.badge}`}>
        {style.symbol}
      </span>
      <code className="text-xs text-gray-300 font-mono flex-1 min-w-0 truncate">{c.path}</code>
      <span className="text-xs text-gray-400 font-mono">
        {c.change === 'ADDED'        && <span className="text-green-400">{JSON.stringify(c.new)}</span>}
        {c.change === 'REMOVED'      && <span className="text-red-400">{JSON.stringify(c.old)}</span>}
        {c.change === 'MODIFIED'     && <><span className="text-red-400 line-through">{JSON.stringify(c.old)}</span> → <span className="text-green-400">{JSON.stringify(c.new)}</span></>}
        {c.change === 'TYPE_CHANGED' && <><span className="text-red-400">{c.old_type}</span> → <span className="text-green-400">{c.new_type}</span></>}
      </span>
      {c.breaking && (
        <span className="shrink-0 px-2 py-0.5 bg-red-600 text-white text-xs font-bold rounded animate-pulse">
          BREAKING
        </span>
      )}
    </div>
  )
}

interface Props {
  result: OperationResponse<SchemaDiffData>
  originalJson: string
  modifiedJson: string
}

export default function SchemaDiffResult({ result, originalJson, modifiedJson }: Props) {
  const { data, warnings } = result
  const { changes, total, breaking } = data

  if (total === 0) {
    return (
      <div className="px-4 py-3 rounded-lg bg-gray-800 border border-gray-700 text-gray-400 text-sm">
        Schemas are structurally identical.
      </div>
    )
  }

  return (
    <div className="flex flex-col gap-4">
      {/* summary */}
      <div className="flex items-center gap-3 flex-wrap">
        <span className="px-3 py-1 bg-gray-700 text-gray-200 rounded-full text-sm font-semibold">
          {total} change{total !== 1 ? 's' : ''}
        </span>
        {breaking > 0 && (
          <span className="px-3 py-1 bg-red-700 text-white rounded-full text-sm font-semibold animate-pulse">
            {breaking} breaking
          </span>
        )}
        {warnings.map((w, i) => (
          <span key={i} className="text-xs text-amber-400">{w.message}</span>
        ))}
      </div>

      {/* changes */}
      <div className="flex flex-col gap-1.5">
        {changes.map((c, i) => <ChangeRow key={i} c={c} />)}
      </div>

      {/* monaco diff view */}
      <DiffEditorPanel original={originalJson} modified={modifiedJson} />
    </div>
  )
}
