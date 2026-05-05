import { useState } from 'react'
import type { OperationResponse, A2AData, A2ASection, SectionCounts, DiffChange } from '../../types/api'
import DiffEditorPanel from '../shared/DiffEditorPanel'

function CountBadge({ n, type }: { n: number; type: 'added' | 'removed' | 'updated' }) {
  if (n === 0) return null
  const style = { added: 'bg-green-800 text-green-200', removed: 'bg-red-800 text-red-200', updated: 'bg-amber-800 text-amber-200' }[type]
  const symbol = { added: '+', removed: '−', updated: '~' }[type]
  return <span className={`px-2 py-0.5 rounded text-xs font-semibold ${style}`}>{symbol}{n} {type}</span>
}

function SectionCard({ name, section }: { name: string; section: A2ASection }) {
  const [open, setOpen] = useState(false)
  const { counts, added, removed, updated } = section
  const hasChanges = counts.added + counts.removed + counts.updated > 0

  return (
    <div className="rounded-lg border border-gray-700 overflow-hidden">
      <button
        onClick={() => setOpen(o => !o)}
        className="w-full flex items-center gap-3 px-4 py-3 bg-gray-800 hover:bg-gray-750 transition-colors text-left"
      >
        <span className="capitalize font-semibold text-gray-200">{name}</span>
        <div className="flex gap-2 flex-wrap">
          <CountBadge n={counts.added} type="added" />
          <CountBadge n={counts.removed} type="removed" />
          <CountBadge n={counts.updated} type="updated" />
          {!hasChanges && <span className="text-xs text-gray-500">no changes</span>}
        </div>
        <span className="ml-auto text-gray-500 text-xs">{open ? '▲' : '▼'}</span>
      </button>

      {open && hasChanges && (
        <div className="p-3 flex flex-col gap-2 bg-gray-900">
          {added.map((item: Record<string, unknown>, i) => (
            <div key={i} className="px-3 py-2 bg-green-950/50 border border-green-900 rounded-lg text-xs font-mono text-green-300">
              <span className="text-green-500 font-bold">+</span> {JSON.stringify(item)}
            </div>
          ))}
          {removed.map((item: Record<string, unknown>, i) => (
            <div key={i} className="px-3 py-2 bg-red-950/50 border border-red-900 rounded-lg text-xs font-mono text-red-300">
              <span className="text-red-500 font-bold">−</span> {JSON.stringify(item)}
            </div>
          ))}
          {updated.map(({ id, changes }: { id: string; changes: DiffChange[] }) => (
            <div key={id} className="px-3 py-2 bg-amber-950/50 border border-amber-900 rounded-lg">
              <p className="text-xs text-amber-400 font-semibold mb-1.5">~ {id}</p>
              <div className="flex flex-col gap-1">
                {changes.map((c: DiffChange, j: number) => (
                  <div key={j} className="text-xs font-mono text-gray-400">
                    <span className="text-gray-500">{c.path}:</span>{' '}
                    <span className="text-red-400 line-through">{JSON.stringify(c.old)}</span>{' → '}
                    <span className="text-green-400">{JSON.stringify(c.new)}</span>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

function SummaryBar({ counts }: { counts: SectionCounts }) {
  return (
    <div className="flex gap-3 flex-wrap">
      <CountBadge n={counts.added} type="added" />
      <CountBadge n={counts.removed} type="removed" />
      <CountBadge n={counts.updated} type="updated" />
    </div>
  )
}

interface Props {
  result: OperationResponse<A2AData>
  leftJson: string
  rightJson: string
}

export default function A2AResult({ result, leftJson, rightJson }: Props) {
  const { data, warnings } = result
  const { sections, total_changes, has_breaking_changes } = data

  if (total_changes === 0) {
    return (
      <div className="px-4 py-3 rounded-lg bg-gray-800 border border-gray-700 text-gray-400 text-sm">
        Agent cards are identical.
      </div>
    )
  }

  return (
    <div className="flex flex-col gap-4">
      {/* header */}
      <div className="flex items-center gap-3 flex-wrap">
        <span className="px-3 py-1 bg-gray-700 text-gray-200 rounded-full text-sm font-semibold">
          {total_changes} raw change{total_changes !== 1 ? 's' : ''}
        </span>
        {has_breaking_changes && (
          <span className="px-3 py-1 bg-red-700 text-white rounded-full text-sm font-semibold animate-pulse">
            Breaking changes detected
          </span>
        )}
      </div>

      {/* per-section summaries */}
      {Object.keys(data.summary).length > 0 && (
        <div className="grid grid-cols-2 gap-2 sm:grid-cols-3">
          {Object.entries(data.summary).map(([name, counts]) => (
            <div key={name} className="px-3 py-2 bg-gray-800 border border-gray-700 rounded-lg">
              <p className="text-xs font-semibold text-gray-400 capitalize mb-1.5">{name}</p>
              <SummaryBar counts={counts} />
            </div>
          ))}
        </div>
      )}

      {/* expandable section details */}
      <div className="flex flex-col gap-2">
        {Object.entries(sections).map(([name, section]) => (
          <SectionCard key={name} name={name} section={section} />
        ))}
      </div>

      {/* warnings */}
      {warnings.map((w, i) => (
        <div key={i} className="text-xs text-amber-400 px-3 py-2 bg-amber-950/40 border border-amber-900 rounded-lg">{w.message}</div>
      ))}

      {/* VS Code diff view */}
      <DiffEditorPanel original={leftJson} modified={rightJson} />
    </div>
  )
}
