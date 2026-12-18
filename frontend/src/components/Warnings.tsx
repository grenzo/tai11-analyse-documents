import type { ResponseWarning } from '../api/client'

/** Réserves du moteur sur un résultat (F29). */
export function Warnings({ warnings }: { warnings: ResponseWarning[] }) {
  if (warnings.length === 0) {
    return null
  }
  return (
    <ul className="warnings" aria-label="Avertissements">
      {warnings.map((warning) => (
        <li key={`${warning.code}-${warning.message}`}>
          <span aria-hidden="true">⚠</span> {warning.message}
        </li>
      ))}
    </ul>
  )
}
