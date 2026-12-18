import { ApiError } from '../api/client'

const ADVICE: Record<string, string> = {
  quota_exceeded: 'Le quota se renouvelle chaque jour. Vos tableaux de bord restent utilisables.',
  rate_limited: 'Vous avez posé beaucoup de questions en peu de temps : patientez quelques minutes.',
  llm_unavailable: 'La panne vient du service de langage, pas de votre question.',
  database_unavailable: 'Prévenez un administrateur si le problème dure.',
}

/** Erreur lisible, avec une suite possible (F32). */
export function ErrorBox({ error, onRetry }: { error: Error; onRetry?: () => void }) {
  const known = error instanceof ApiError ? error : null
  const advice = known && ADVICE[known.code]
  return (
    <div role="alert" className="box box--error">
      <h2>{known?.title ?? 'Erreur inattendue'}</h2>
      <p>{known?.message ?? 'La page a rencontré un problème. Rechargez-la.'}</p>
      {advice && <p>{advice}</p>}
      {onRetry && (
        <button type="button" className="secondary" onClick={onRetry}>
          Réessayer
        </button>
      )}
    </div>
  )
}
