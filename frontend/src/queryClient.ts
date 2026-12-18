import { QueryClient } from '@tanstack/react-query'
import { ApiError } from './api/client'

/**
 * `networkMode: 'always'` : hors ligne, un appel échoue tout de suite avec un message, au lieu
 * d'attendre le réseau et de partir plus tard à l'insu de l'utilisateur (F32).
 */
export function createQueryClient(retries = 1): QueryClient {
  // Un refus (droits, ressource absente) ne change pas en insistant.
  const retry = (count: number, error: Error) =>
    count < retries && !(error instanceof ApiError && error.status >= 400 && error.status < 500)
  return new QueryClient({
    defaultOptions: { queries: { retry, networkMode: 'always' }, mutations: { networkMode: 'always' } },
  })
}
