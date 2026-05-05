import { useState } from 'react'
import { DiffEditor } from '@monaco-editor/react'

interface Props {
  original: string
  modified: string
  height?: string
}

export default function DiffEditorPanel({ original, modified, height = '320px' }: Props) {
  const [open, setOpen] = useState(true)

  return (
    <div className="rounded-lg border border-gray-700 overflow-hidden">
      <button
        onClick={() => setOpen(o => !o)}
        className="w-full flex items-center gap-2 px-4 py-2.5 bg-gray-800 hover:bg-gray-750 text-sm font-medium text-gray-300 transition-colors"
      >
        <span className="text-gray-500">{open ? '▼' : '▶'}</span>
        <span>Side-by-side diff</span>
        <span className="ml-auto text-xs text-gray-500">VS Code view</span>
      </button>
      {open && (
        <DiffEditor
          height={height}
          language="json"
          original={original}
          modified={modified}
          theme="vs-dark"
          options={{
            readOnly: true,
            renderSideBySide: true,
            minimap: { enabled: false },
            fontSize: 13,
            scrollBeyondLastLine: false,
            wordWrap: 'on',
            automaticLayout: true,
          }}
        />
      )}
    </div>
  )
}
