import type { OperationResponse, ValidateData } from '../../types/api'

interface Props {
  result: OperationResponse<ValidateData>
  lineMap?: Record<string, number>   // path → line number resolved from raw editor string
}

export default function ValidationResult({ result, lineMap = {} }: Props) {
  const { success, data, errors, warnings } = result

  return (
    <div className="flex flex-col gap-4">
      {/* status banner */}
      <div className={`flex items-center gap-3 px-4 py-3 rounded-lg ${success ? 'bg-green-950 border border-green-800' : 'bg-red-950 border border-red-800'}`}>
        <span className={`text-xl ${success ? 'text-green-400' : 'text-red-400'}`}>
          {success ? '✓' : '✗'}
        </span>
        <div>
          <p className={`font-semibold ${success ? 'text-green-300' : 'text-red-300'}`}>
            {success ? 'Document is valid' : `${data.error_count} validation error${data.error_count !== 1 ? 's' : ''}`}
          </p>
          {!success && (
            <p className="text-xs text-gray-400 mt-0.5">
              Red lines in the editor show exactly where each error is.
            </p>
          )}
        </div>
      </div>

      {/* error list */}
      {errors.length > 0 && (
        <div className="flex flex-col gap-1.5">
          <p className="text-xs font-semibold uppercase tracking-widest text-gray-500 px-1">Errors</p>
          {errors.map((e, i) => {
            const lineNum = lineMap[e.path]
            return (
              <div key={i} className="flex items-start gap-3 px-3 py-2.5 bg-red-950/60 border border-red-900 rounded-lg">
                {/* line number badge */}
                {lineNum != null && (
                  <span className="shrink-0 px-1.5 py-0.5 bg-red-900/80 text-red-300 text-xs rounded font-mono">
                    L{lineNum}
                  </span>
                )}
                {/* key path */}
                <code className="shrink-0 px-2 py-0.5 bg-red-900 text-red-300 text-xs rounded font-mono">
                  {e.path}
                </code>
                {/* message */}
                <span className="text-sm text-red-200">{e.message}</span>
              </div>
            )
          })}
        </div>
      )}

      {/* warnings */}
      {warnings.length > 0 && (
        <div className="flex flex-col gap-1.5">
          <p className="text-xs font-semibold uppercase tracking-widest text-gray-500 px-1">Warnings</p>
          {warnings.map((w, i) => (
            <div key={i} className="px-3 py-2 bg-amber-950/60 border border-amber-900 rounded-lg text-sm text-amber-300">
              {w.message}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
