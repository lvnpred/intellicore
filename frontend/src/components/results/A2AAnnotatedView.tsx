import type { OperationResponse, A2AData, DiffChange, SectionCounts } from '../../types/api'

// ── local types ─────────────────────────────────────────────────────────────────────────

interface Skill {
  id: string
  name?: string
  version?: string
  [key: string]: unknown
}

interface A2ACardData {
  name?: string
  version?: string
  skills?: Skill[]
  capabilities?: string[]
  [key: string]: unknown
}

// ── helpers ────────────────────────────────────────────────────────────────────────────

function topLevelChange(rawDiff: DiffChange[], field: string) {
  return rawDiff.find(c => c.path === field && c.change === 'MODIFIED')
}

function parseCard(json: string): A2ACardData {
  try { return JSON.parse(json) as A2ACardData } catch { return {} }
}

// ── sub-components ────────────────────────────────────────────────────────────────────

function ChangeBadge({ n, type }: { n: number; type: 'added' | 'removed' | 'updated' }) {
  if (n === 0) return null
  const cls = {
    added:   'bg-green-800 text-green-200',
    removed: 'bg-red-800 text-red-200',
    updated: 'bg-amber-800 text-amber-200',
  }[type]
  const sym = { added: '+', removed: '−', updated: '~' }[type]
  return (
    <span className={`px-2 py-0.5 rounded text-xs font-semibold ${cls}`}>
      {sym}{n} {type}
    </span>
  )
}

function SectionHeader({ label, counts }: { label: string; counts?: SectionCounts }) {
  return (
    <div className="flex items-center gap-2 mb-2">
      <p className="text-xs font-semibold text-gray-500 uppercase tracking-wider">{label}</p>
      {counts && (
        <div className="flex gap-1.5">
          <ChangeBadge n={counts.added}   type="added"   />
          <ChangeBadge n={counts.updated} type="updated" />
          <ChangeBadge n={counts.removed} type="removed" />
        </div>
      )}
    </div>
  )
}

function FieldRow({ label, value, oldValue }: { label: string; value: string; oldValue?: string }) {
  const changed = oldValue !== undefined
  return (
    <div className={`flex items-center gap-3 px-3 py-2 rounded text-sm ${changed ? 'bg-amber-950/50 border border-amber-900' : 'bg-gray-800/50'}`}>
      <span className="text-xs text-gray-500 w-16 shrink-0">{label}</span>
      <span className="font-mono text-gray-200">{value}</span>
      {changed && (
        <>
          <span className="text-xs text-amber-400 font-mono">← was {oldValue}</span>
          <span className="ml-auto text-xs bg-amber-800 text-amber-200 px-1.5 py-0.5 rounded font-semibold">modified</span>
        </>
      )}
    </div>
  )
}

function SkillRow({ skill, state, changes }: {
  skill: Skill
  state: 'unchanged' | 'added' | 'updated' | 'removed'
  changes?: DiffChange[]
}) {
  const rowCls = {
    unchanged: 'bg-gray-800/50',
    added:     'bg-green-950/50 border border-green-900',
    updated:   'bg-amber-950/50 border border-amber-900',
    removed:   'bg-red-950/50 border border-red-900 opacity-70',
  }[state]

  const badgeCls = {
    unchanged: '',
    added:   'bg-green-800 text-green-200',
    updated: 'bg-amber-800 text-amber-200',
    removed: 'bg-red-800 text-red-200',
  }[state]

  const idCls = {
    unchanged: 'text-gray-300',
    added:     'text-green-300',
    updated:   'text-amber-300',
    removed:   'text-red-400 line-through',
  }[state]

  return (
    <div className={`rounded px-3 py-2 ${rowCls}`}>
      <div className="flex items-center gap-3">
        <span className="w-3 shrink-0 text-xs font-bold">
          {state === 'added'   && <span className="text-green-500">+</span>}
          {state === 'updated' && <span className="text-amber-500">~</span>}
          {state === 'removed' && <span className="text-red-500">−</span>}
        </span>
        <span className={`text-sm font-mono ${idCls}`}>{skill.id || '—'}</span>
        {skill.name    && <span className="text-xs text-gray-400">{skill.name}</span>}
        {skill.version && <span className="text-xs text-gray-500">v{skill.version}</span>}
        {state !== 'unchanged' && (
          <span className={`ml-auto text-xs px-1.5 py-0.5 rounded font-semibold ${badgeCls}`}>{state}</span>
        )}
      </div>
      {state === 'updated' && changes && changes.length > 0 && (
        <div className="mt-1.5 pl-7 flex flex-col gap-0.5">
          {changes.map((c, i) => (
            <div key={i} className="text-xs font-mono text-gray-400">
              <span className="text-gray-500">{c.path}:</span>{' '}
              <span className="text-red-400 line-through">{JSON.stringify(c.old)}</span>
              {' → '}
              <span className="text-green-400">{JSON.stringify(c.new)}</span>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

// ── main component ───────────────────────────────────────────────────────────────────────

interface Props {
  result: OperationResponse<A2AData>
  v2Json: string
}

export default function A2AAnnotatedView({ result, v2Json }: Props) {
  const { data, warnings } = result
  const { sections, raw_diff, total_changes, has_breaking_changes } = data
  const v2 = parseCard(v2Json)

  if (total_changes === 0) {
    return (
      <div className="px-4 py-3 rounded-lg bg-gray-800 border border-gray-700 text-gray-400 text-sm">
        Agent cards are identical.
      </div>
    )
  }

  const nameChange    = topLevelChange(raw_diff, 'name')
  const versionChange = topLevelChange(raw_diff, 'version')

  const skillsSection = sections['skills']
  const capsSection   = sections['capabilities']

  const totalAdded   = Object.values(data.summary).reduce((s, c) => s + c.added,   0)
  const totalUpdated = Object.values(data.summary).reduce((s, c) => s + c.updated, 0)
  const totalRemoved = Object.values(data.summary).reduce((s, c) => s + c.removed, 0)

  const addedSkillIds   = new Set((skillsSection?.added   ?? []).map(s => (s as Skill).id))
  const updatedSkillMap = new Map((skillsSection?.updated ?? []).map(u => [u.id, u.changes]))
  const removedSkills   = (skillsSection?.removed ?? []) as Skill[]

  const addedCaps   = new Set((capsSection?.added   ?? []) as string[])
  const removedCaps = new Set((capsSection?.removed ?? []) as string[])

  return (
    <div className="flex flex-col gap-4">
      {/* summary bar */}
      <div className="rounded-lg border border-gray-700 bg-gray-800/60 px-4 py-3 flex items-center gap-3 flex-wrap">
        <span className="text-sm font-semibold text-gray-300 mr-1">
          {total_changes} change{total_changes !== 1 ? 's' : ''}
        </span>
        <div className="flex gap-2 flex-wrap">
          <ChangeBadge n={totalAdded}   type="added"   />
          <ChangeBadge n={totalUpdated} type="updated" />
          <ChangeBadge n={totalRemoved} type="removed" />
        </div>
        {has_breaking_changes && (
          <span className="ml-auto px-3 py-1 bg-red-700 text-white rounded-full text-xs font-semibold animate-pulse">
            Breaking changes
          </span>
        )}
        {warnings.map((w, i) => (
          <span key={i} className="text-xs text-amber-400">{w.message}</span>
        ))}
      </div>

      {/* annotated form view of v2 */}
      <div className="rounded-xl border border-gray-700 bg-gray-900 overflow-hidden">
        <div className="px-4 py-3 bg-gray-800 border-b border-gray-700 flex items-center gap-2">
          <span className="text-sm font-semibold text-gray-200">Agent Card</span>
          <span className="text-xs text-gray-500">v2 — annotated</span>
        </div>

        <div className="p-4 flex flex-col gap-5">

          {/* identity fields */}
          <div className="flex flex-col gap-1.5">
            {v2.name    !== undefined && (
              <FieldRow label="name"    value={String(v2.name)}    oldValue={nameChange    ? String(nameChange.old)    : undefined} />
            )}
            {v2.version !== undefined && (
              <FieldRow label="version" value={String(v2.version)} oldValue={versionChange ? String(versionChange.old) : undefined} />
            )}
          </div>

          {/* skills */}
          {(v2.skills?.length || removedSkills.length > 0) && (
            <div>
              <SectionHeader label="Skills" counts={skillsSection?.counts} />
              <div className="flex flex-col gap-1.5">
                {(v2.skills ?? []).map(skill => (
                  <SkillRow
                    key={skill.id}
                    skill={skill}
                    state={
                      addedSkillIds.has(skill.id)     ? 'added'
                      : updatedSkillMap.has(skill.id) ? 'updated'
                      : 'unchanged'
                    }
                    changes={updatedSkillMap.get(skill.id)}
                  />
                ))}
                {removedSkills.map((skill, i) => (
                  <SkillRow key={`rm-${i}`} skill={skill} state="removed" />
                ))}
              </div>
            </div>
          )}

          {/* capabilities */}
          {(v2.capabilities?.length || removedCaps.size > 0) && (
            <div>
              <SectionHeader label="Capabilities" counts={capsSection?.counts} />
              <div className="flex flex-wrap gap-2">
                {(v2.capabilities ?? []).map((cap, i) => (
                  <span
                    key={i}
                    className={`px-3 py-1 rounded-full text-xs font-medium ${
                      addedCaps.has(cap)
                        ? 'bg-green-900 text-green-200 border border-green-700'
                        : 'bg-gray-700 text-gray-300'
                    }`}
                  >
                    {addedCaps.has(cap) && <span className="mr-1 font-bold">+</span>}
                    {cap}
                  </span>
                ))}
                {[...removedCaps].map((cap, i) => (
                  <span key={`rm-${i}`} className="px-3 py-1 rounded-full text-xs font-medium bg-red-950/60 text-red-400 border border-red-900 line-through opacity-75">
                    {cap}
                  </span>
                ))}
              </div>
            </div>
          )}

        </div>
      </div>
    </div>
  )
}
