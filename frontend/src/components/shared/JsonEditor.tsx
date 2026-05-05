import { useRef, useEffect, useCallback } from 'react'
import Editor, { type Monaco } from '@monaco-editor/react'
import type { editor } from 'monaco-editor'

export type DecorationType = 'error' | 'covered' | 'extra'

export interface DecorationLine {
  line: number
  message: string
  type: DecorationType
}

const DECORATION_STYLES: Record<DecorationType, { lineClass: string; glyphClass: string; rulerColor: string }> = {
  error:   { lineClass: 'validation-error-line',  glyphClass: 'validation-error-glyph',  rulerColor: '#ef4444' },
  covered: { lineClass: 'coverage-covered-line',  glyphClass: 'coverage-covered-glyph',  rulerColor: '#22c55e' },
  extra:   { lineClass: 'coverage-extra-line',    glyphClass: 'coverage-extra-glyph',    rulerColor: '#f59e0b' },
}

interface Props {
  label: string
  value: string
  onChange: (v: string) => void
  height?: string
  readOnly?: boolean
  decorations?: DecorationLine[]
}

export default function JsonEditor({
  label,
  value,
  onChange,
  height = '240px',
  readOnly = false,
  decorations = [],
}: Props) {
  const editorRef = useRef<editor.IStandaloneCodeEditor | null>(null)
  const monacoRef = useRef<Monaco | null>(null)
  const decorationIdsRef = useRef<string[]>([])

  let parseError: string | null = null
  try { if (value.trim()) JSON.parse(value) } catch (e: unknown) {
    parseError = (e as Error).message
  }

  const applyDecorations = useCallback((
    ed: editor.IStandaloneCodeEditor,
    mo: Monaco,
    items: DecorationLine[],
  ) => {
    decorationIdsRef.current = ed.deltaDecorations(
      decorationIdsRef.current,
      items.map(({ line, message, type }) => {
        const style = DECORATION_STYLES[type]
        return {
          range: new mo.Range(line, 1, line, 1),
          options: {
            isWholeLine: true,
            className: style.lineClass,
            glyphMarginClassName: style.glyphClass,
            hoverMessage: { value: message },
            overviewRuler: { color: style.rulerColor, position: 4 },
          },
        }
      }),
    )
  }, [])

  useEffect(() => {
    const ed = editorRef.current
    const mo = monacoRef.current
    if (!ed || !mo) return
    applyDecorations(ed, mo, decorations)
  }, [decorations, applyDecorations])

  const hasDecorations = decorations.length > 0
  const hasErrors = decorations.some(d => d.type === 'error')

  return (
    <div className="flex flex-col gap-1">
      <div className="flex items-center justify-between px-1">
        <span className="text-xs font-semibold uppercase tracking-widest text-gray-400">{label}</span>
        {parseError && (
          <span className="text-xs text-red-400 font-mono truncate max-w-xs">{parseError}</span>
        )}
      </div>
      <div className={`rounded-lg overflow-hidden border ${parseError || hasErrors ? 'border-red-700' : hasDecorations ? 'border-gray-600' : 'border-gray-700'}`}>
        <Editor
          height={height}
          language="json"
          value={value}
          theme="vs-dark"
          onMount={(ed, mo) => {
            editorRef.current = ed
            monacoRef.current = mo
            if (decorations.length > 0) applyDecorations(ed, mo, decorations)
          }}
          onChange={(v) => onChange(v ?? '')}
          options={{
            minimap: { enabled: false },
            fontSize: 13,
            lineNumbers: 'on',
            scrollBeyondLastLine: false,
            readOnly,
            wordWrap: 'on',
            renderLineHighlight: 'none',
            overviewRulerLanes: hasDecorations ? 1 : 0,
            folding: true,
            automaticLayout: true,
            glyphMargin: true,
          }}
        />
      </div>
    </div>
  )
}
