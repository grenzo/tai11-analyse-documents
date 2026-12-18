import { QueryClient } from '@tanstack/react-query'

/**
 * `networkMode: 'always'` : hors ligne, un appel échoue tout de suite avec un message, au lieu
 * d'attendre le réseau et de partir plus tard à l'insu de l'utilisateur (F32).
 */
export function createQueryClient(retry: number | false = 1): QueryClient {
  return new QueryClient({
    defaultOptions: { queries: { retry, networkMode: 'always' }, mutations: { networkMode: 'always' } },
  })
}
