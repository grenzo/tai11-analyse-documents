// Page affichée, d'après l'adresse (`#/tableaux/<id>`) : retour arrière et liens fonctionnent.
import { useSyncExternalStore } from 'react'

export const ADMIN_TABS = { activite: 'Activité', exemples: 'Exemples', comptes: 'Comptes' }
export type AdminTab = keyof typeof ADMIN_TABS
export type Route =
  | { page: 'question' }
  | { page: 'dashboards'; id: string | null }
  | { page: 'documents' }
  | { page: 'admin'; tab: AdminTab }

export const QUESTION_HREF = '#/'
export const DASHBOARDS_HREF = '#/tableaux'
export const DOCUMENTS_HREF = '#/documents'

export function dashboardHref(id: string): string {
  return `${DASHBOARDS_HREF}/${id}`
}

export function adminHref(tab: AdminTab): string {
  return tab === 'activite' ? '#/administration' : `#/administration/${tab}`
}

function parse(hash: string): Route {
  const board = /^#\/tableaux(?:\/([0-9a-f-]{36}))?$/.exec(hash)
  if (board) {
    return { page: 'dashboards', id: board[1] ?? null }
  }
  if (hash === DOCUMENTS_HREF) {
    return { page: 'documents' }
  }
  const tab = (Object.keys(ADMIN_TABS) as AdminTab[]).find((name) => adminHref(name) === hash)
  return tab ? { page: 'admin', tab } : { page: 'question' }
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
  return parse(useSyncExternalStore(subscribe, read))
}
