import { useId, useState } from 'react'
import type { Confidence } from '../api/client'

const LEVELS: Record<Confidence['level'], { icon: string; className: string }> = {
  élevée: { icon: '●●●', className: 'badge--high' },
  moyenne: { icon: '●●○', className: 'badge--medium' },
  faible: { icon: '●○○', className: 'badge--low' },
}

/** Badge de confiance ; ses raisons s'ouvrent au survol, au clavier et au toucher (F25). */
export function ConfidenceBadge({ confidence }: { confidence: Confidence }) {
  const id = useId()
  const [open, setOpen] = useState(false)
  const level = LEVELS[confidence.level]
  return (
    <span
      className="badge-box"
      onMouseEnter={() => {
        setOpen(true)
      }}
      onMouseLeave={() => {
        setOpen(false)
      }}
    >
      <button
        type="button"
        className={`badge ${level.className}`}
        aria-describedby={id}
        onFocus={() => {
          setOpen(true)
        }}
        onBlur={() => {
          setOpen(false)
        }}
        onClick={() => {
          setOpen(true)
        }}
        onKeyDown={(event) => {
          if (event.key === 'Escape') {
            setOpen(false)
          }
        }}
      >
        <span aria-hidden="true">{level.icon}</span> Confiance {confidence.level}
      </button>
      <span role="tooltip" id={id} className="tooltip" hidden={!open}>
        {confidence.reasons.map((reason) => (
          <span key={reason} className="tooltip__line">
            {reason}
          </span>
        ))}
      </span>
    </span>
  )
}
