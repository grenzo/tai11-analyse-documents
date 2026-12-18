import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useEffect, useMemo, useState, type ReactNode } from 'react'
import {
  getHealth,
  getSession,
  logout,
  rememberSession,
  renewSession,
  setSessionLostHandler,
  type Session,
} from '../api/client'
import { QUESTION_HREF } from '../lib/route'
import { LoginPage } from '../pages/LoginPage'
import { clearDraft, readDraft, SessionContext } from '../session'
import { ErrorBox } from './ErrorBox'

const SESSION_KEY = ['session']
const CHECK_EVERY_MS = 60_000
const LONGEST_TIMER_MS = 2 ** 31 - 1

/** Ouvre l'application à un compte connecté, ou à tous en mode démonstration (ADR 0007). */
export function SessionGate({ children }: { children: ReactNode }) {
  const client = useQueryClient()
  const [expired, setExpired] = useState(false)
  const session = useQuery({
    queryKey: SESSION_KEY,
    staleTime: Infinity,
    queryFn: async (): Promise<Session | 'demo' | null> => {
      const health = await getHealth()
      const found = health.accounts === 'off' ? 'demo' : await getSession()
      rememberSession(found === 'demo' ? null : found)
      return found
    },
  })
  // Seul le serveur peut effacer le cookie : sans son accord, la session est toujours ouverte.
  const {
    mutate: leave,
    error: logoutError,
    reset: forgetLogout,
  } = useMutation({
    mutationFn: logout,
    onSuccess: () => {
      rememberSession(null)
      clearDraft()
      client.clear() // rien d'un compte ne reste pour le suivant
      window.location.hash = QUESTION_HREF
      client.setQueryData(SESSION_KEY, null)
    },
  })

  useEffect(() => {
    setSessionLostHandler(() => {
      if (client.getQueryData(SESSION_KEY)) {
        rememberSession(null)
        client.clear()
        client.setQueryData(SESSION_KEY, null)
        setExpired(true)
      }
    })
    return () => {
      setSessionLostHandler(null)
    }
  }, [client])

  const current = session.data === 'demo' ? null : (session.data ?? null)
  const state = useMemo(
    () => ({
      session: current,
      logout: () => {
        leave()
      },
      logoutError,
    }),
    [current, leave, logoutError],
  )

  // Page laissée ouverte : à l'échéance, le serveur est interrogé (l'horloge du poste peut être
  // fausse) et sa réponse 401 ferme la page. Au retour sur l'onglet, un autre compte a pu se
  // connecter dans le même navigateur : la page du précédent se ferme aussi.
  useEffect(() => {
    if (!current) {
      return
    }
    let timer = 0
    let stopped = false
    const plan = (wait: number) => {
      timer = window.setTimeout(() => {
        void renewSession()
          .catch(() => false)
          .then(() => {
            if (!stopped) {
              plan(CHECK_EVERY_MS)
            }
          })
      }, wait)
    }
    const left = Date.parse(current.expires_at) - Date.now()
    plan(Math.min(Math.max(left, CHECK_EVERY_MS), LONGEST_TIMER_MS))
    const onReturn = () => {
      if (document.visibilityState === 'visible') {
        renewSession().catch(() => false)
      }
    }
    document.addEventListener('visibilitychange', onReturn)
    return () => {
      document.removeEventListener('visibilitychange', onReturn)
      stopped = true
      window.clearTimeout(timer)
    }
  }, [current])

  if (session.isPending) {
    return (
      <p role="status" className="login">
        Connexion au serveur…
      </p>
    )
  }
  if (session.isError) {
    return (
      <main className="login">
        <ErrorBox error={session.error} onRetry={() => void session.refetch()} />
      </main>
    )
  }
  if (session.data === null) {
    return (
      <LoginPage
        notice={expired ? 'Votre session a expiré. Reconnectez-vous pour continuer.' : null}
        onLogin={(opened) => {
          setExpired(false)
          forgetLogout()
          if (!readDraft(opened.user.id)) {
            clearDraft() // jamais la question d'un autre compte
          }
          client.removeQueries({ predicate: (query) => query.queryKey[0] !== SESSION_KEY[0] })
          rememberSession(opened)
          client.setQueryData(SESSION_KEY, opened)
        }}
      />
    )
  }
  return <SessionContext value={state}>{children}</SessionContext>
}
