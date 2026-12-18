import { useCallback, useSyncExternalStore } from 'react'
import type { Theme } from './chart'

function useMedia(query: string): boolean {
  const subscribe = useCallback(
    (notify: () => void) => {
      const media = window.matchMedia(query)
      media.addEventListener('change', notify)
      return () => {
        media.removeEventListener('change', notify)
      }
    },
    [query],
  )
  return useSyncExternalStore(subscribe, () => window.matchMedia(query).matches)
}

/** Thème du système, suivi en direct par les graphiques. */
export function useTheme(): Theme {
  return useMedia('(prefers-color-scheme: dark)') ? 'dark' : 'light'
}

/** Écran étroit (téléphone) : les noms de catégories ne tiennent pas côte à côte. */
export function useNarrow(): boolean {
  return useMedia('(max-width: 40rem)')
}
