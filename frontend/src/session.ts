import { createContext, useContext } from 'react'
import type { Session } from './api/client'

export interface SessionState {
  /** Null en mode démonstration : ni compte, ni journal, ni documents. */
  session: Session | null
  logout: () => void
}

export const SessionContext = createContext<SessionState>({ session: null, logout: () => undefined })

export function useSession(): SessionState {
  return useContext(SessionContext)
}
