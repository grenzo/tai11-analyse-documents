import { useSyncExternalStore } from 'react'
import type { Theme } from './chart'

const QUERY = '(prefers-color-scheme: dark)'

function subscribe(notify: () => void): () => void {
  const media = window.matchMedia(QUERY)
  media.addEventListener('change', notify)
  return () => {
    media.removeEventListener('change', notify)
  }
}

/** Thème du système, suivi en direct par les graphiques. */
export function useTheme(): Theme {
  return useSyncExternalStore(subscribe, () => (window.matchMedia(QUERY).matches ? 'dark' : 'light'))
}
