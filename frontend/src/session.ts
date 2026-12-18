import { createContext, useContext } from 'react'
import type { Session } from './api/client'

export interface SessionState {
  /** Null en mode démonstration : ni compte, ni journal, ni documents. */
  session: Session | null
  logout: () => void
  /** Déconnexion refusée ou impossible : la session est toujours ouverte. */
  logoutError: Error | null
}

export const SessionContext = createContext<SessionState>({
  session: null,
  logout: () => undefined,
  logoutError: null,
})

export function useSession(): SessionState {
  return useContext(SessionContext)
}

// Question en cours de saisie, en mémoire : rendue au même compte si sa session expire.
let draft: { user: number | null; text: string } | null = null

export function saveDraft(user: number | null, text: string): void {
  draft = { user, text }
}

export function readDraft(user: number | null): string {
  return draft?.user === user ? draft.text : ''
}

export function clearDraft(): void {
  draft = null
}
