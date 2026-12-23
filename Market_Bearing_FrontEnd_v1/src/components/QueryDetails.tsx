import { useState } from 'react'
import type { Evidence } from '../types'

export function QueryDetails({ evidence }: { evidence: Evidence | null }) {
  const [open, setOpen] = useState(false)
  if (!evidence) return null
  const sql = evidence.sql.filter(Boolean).join('\n\n')
  return (
    <div className="disclosure">
      <button type="button" onClick={() => setOpen((value) => !value)}>
        {open ? 'Hide how this was calculated' : 'How this was calculated'}
      </button>
      {open && (
        <div className="sql">
          {Object.entries(evidence.definitions).map(([key, text]) => <p key={key}>{text}</p>)}
          <p>Snapshot: {evidence.snapshots.join(', ')}. Source: {evidence.data_source}.</p>
          {evidence.caveats.map((item) => <p key={item}>{item}</p>)}
          <pre>{sql}</pre>
          <button
            className="btn"
            type="button"
            onClick={() => navigator.clipboard.writeText(sql)}
          >
            Copy SQL
          </button>
        </div>
      )}
    </div>
  )
}
