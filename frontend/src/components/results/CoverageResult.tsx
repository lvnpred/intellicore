import type { OperationResponse, CoverageData } from '../../types/api'

interface PathChipProps {
  path: string
  color: string
  line?: number
}

function PathChip({ path, color, line }: PathChipProps) {
  return (
    <div className={`inline-flex items-center gap-1.5 px-2 py-0.5 rounded text-xs font-mono ${color}`}>
      {line != null && (
        <span className="opacity-50 text-[10px]">L{line}</span>
      )}
      <span>{path}</span>
    </div>
  )
}

function Section({ title, paths, chipColor, emptyLabel, lineMap }: {
  title: string
  paths: string[]
  chipColor: string
  emptyLabel: string
  lineMap?: Record<string, number>
}) {
  return (
    <div>
      <p className="text-xs font-semibold uppercase tracking-widest text-gray-500 mb-2">{title}</p>
      {paths.length === 0
        ? <p className="text-sm text-gray-600 italic">{emptyLabel}</p>
        : (
          <div className="flex flex-wrap gap-1.5">
            {paths.map(p => (
              <PathChip key={p} path={p} color={chipColor} line={lineMap?.[p]} />
            ))}
          </div>
        )
      }
    </div>
  )
}

interface Props {
  result: OperationResponse<CoverageData>
  lineMap?: Record<string, number>
}

export default function CoverageResult({ result, lineMap = {} }: Props) {
  const { data, warnings } = result
  const { covered, missing, extra, coverage_pct, total_schema_paths } = data

  const barColor = coverage_pct === 100 ? 'bg-green-500' : coverage_pct >= 60 ? 'bg-amber-500' : 'bg-red-500'

  return (
    <div className="flex flex-col gap-5">
      {/* progress bar */}
      <div className="flex flex-col gap-2">
        <div className="flex items-end justify-between">
          <span className="text-xs font-semibold uppercase tracking-widest text-gray-400">Schema Coverage</span>
          <span className={`text-3xl font-bold ${coverage_pct === 100 ? 'text-green-400' : coverage_pct >= 60 ? 'text-amber-400' : 'text-red-400'}`}>
            {coverage_pct}%
          </span>
        </div>
        <div className="w-full h-3 bg-gray-800 rounded-full overflow-hidden">
          <div className={`h-full rounded-full transition-all duration-500 ${barColor}`} style={{ width: `${coverage_pct}%` }} />
        </div>
        <div className="flex gap-4 text-xs text-gray-500">
          <span>{total_schema_paths} schema path{total_schema_paths !== 1 ? 's' : ''}</span>
          <span className="text-green-500">{covered.length} covered</span>
          <span className="text-red-500">{missing.length} missing</span>
          {extra.length > 0 && <span className="text-amber-500">{extra.length} extra</span>}
        </div>
      </div>

      {/* legend */}
      <div className="flex gap-4 text-xs text-gray-500 px-1">
        <span className="flex items-center gap-1.5">
          <span className="inline-block w-2.5 h-2.5 rounded-full bg-green-500" /> covered in editor
        </span>
        <span className="flex items-center gap-1.5">
          <span className="inline-block w-2.5 h-2.5 rounded-full bg-amber-500" /> extra in editor
        </span>
        <span className="flex items-center gap-1.5">
          <span className="inline-block w-2.5 h-2.5 rounded-full bg-red-500" /> missing — needs to be added
        </span>
      </div>

      {/* covered paths */}
      <Section
        title="Covered"
        paths={covered}
        chipColor="bg-green-950 text-green-400 border border-green-800"
        emptyLabel="No paths covered"
        lineMap={lineMap}
      />

      {/* missing paths */}
      {missing.length > 0 && (
        <div>
          <p className="text-xs font-semibold uppercase tracking-widest text-gray-500 mb-2">
            Missing from document — needs to be added
          </p>
          <div className="flex flex-col gap-1.5">
            {missing.map(p => (
              <div key={p} className="flex items-center gap-3 px-3 py-2 bg-red-950/50 border border-red-900 rounded-lg">
                <span className="text-red-400 text-sm">+</span>
                <code className="text-xs font-mono text-red-300">{p}</code>
                <span className="text-xs text-gray-500 ml-auto">not present in document</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* extra paths */}
      <Section
        title="Extra (not in schema)"
        paths={extra}
        chipColor="bg-amber-950 text-amber-400 border border-amber-800"
        emptyLabel="No extra paths"
        lineMap={lineMap}
      />

      {warnings.map((w, i) => (
        <div key={i} className="text-xs text-amber-400 px-3 py-2 bg-amber-950/40 border border-amber-900 rounded-lg">
          {w.message}
        </div>
      ))}
    </div>
  )
}
