import { useState } from 'react'
import ValidationTab       from './tabs/ValidationTab'
import SchemaEvolutionTab  from './tabs/SchemaEvolutionTab'
import StructuralCoverageTab from './tabs/StructuralCoverageTab'
import A2ACardDiffTab      from './tabs/A2ACardDiffTab'

type Tab = 'validation' | 'schema-evolution' | 'coverage' | 'a2a'

const TABS: { id: Tab; label: string; description: string }[] = [
  { id: 'validation',       label: 'Validation',       description: 'Validate JSON against a schema' },
  { id: 'schema-evolution', label: 'Schema Evolution', description: 'Compare schema versions' },
  { id: 'coverage',         label: 'Coverage',         description: 'Schema path coverage' },
  { id: 'a2a',              label: 'A2A Card Diff',    description: 'Compare agent cards' },
]

export default function App() {
  const [active, setActive] = useState<Tab>('validation')

  return (
    <div className="min-h-screen bg-gray-950 flex flex-col">
      {/* header */}
      <header className="border-b border-gray-800 bg-gray-900 px-6 py-4 flex items-center gap-3">
        <div className="w-7 h-7 rounded-lg bg-indigo-600 flex items-center justify-center">
          <span className="text-white text-xs font-black">IC</span>
        </div>
        <div>
          <h1 className="font-bold text-white text-sm leading-tight">IntelliCore</h1>
          <p className="text-xs text-gray-500 leading-tight">JSON Intelligence Platform</p>
        </div>
      </header>

      {/* tab nav */}
      <nav className="border-b border-gray-800 bg-gray-900 px-6 flex gap-1">
        {TABS.map(tab => (
          <button
            key={tab.id}
            onClick={() => setActive(tab.id)}
            className={`px-4 py-3 text-sm font-medium transition-colors border-b-2 -mb-px ${
              active === tab.id
                ? 'border-indigo-500 text-indigo-400'
                : 'border-transparent text-gray-400 hover:text-gray-200'
            }`}
          >
            {tab.label}
          </button>
        ))}
      </nav>

      {/* content */}
      <main className="flex-1 overflow-auto p-6 max-w-7xl mx-auto w-full">
        {active === 'validation'       && <ValidationTab />}
        {active === 'schema-evolution' && <SchemaEvolutionTab />}
        {active === 'coverage'         && <StructuralCoverageTab />}
        {active === 'a2a'              && <A2ACardDiffTab />}
      </main>
    </div>
  )
}
