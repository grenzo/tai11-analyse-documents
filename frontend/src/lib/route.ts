// Page affichée, d'après l'adresse (`#/tableaux/<id>`) : retour arrière et liens fonctionnent.
import { useSyncExternalStore } from 'react'

export type Route = { page: 'question' } | { page: 'dashboards'; id: string | null }

export const QUESTION_HREF = '#/'
export const DASHBOARDS_HREF = '#/tableaux'

export function dashboardHref(id: string): string {
  return `${DASHBOARDS_HREF}/${id}`
}

let last = ''

function read(): string {
  const { hash } = window.location
  if (hash === '' || hash.startsWith('#/')) {
    last = hash // une ancre de la page (« Aller au contenu ») ne change pas de page
  }
  return last
}

function subscribe(notify: () => void): () => void {
  window.addEventListener('hashchange', notify)
  return () => {
    window.removeEventListener('hashchange', notify)
  }
}

export function useRoute(): Route {
  const found = /^#\/tableaux(?:\/([0-9a-f-]{36}))?$/.exec(useSyncExternalStore(subscribe, read))
  return found ? { page: 'dashboards', id: found[1] ?? null } : { page: 'question' }
}
