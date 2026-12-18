import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useEffect, useMemo, useState, type ReactNode } from 'react'
import { getHealth, getSession, logout, setCsrfToken, setSessionLostHandler, type Session } from '../api/client'
import { LoginPage } from '../pages/LoginPage'
import { SessionContext } from '../session'
import { ErrorBox } from './ErrorBox'

const SESSION_KEY = ['session']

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
      setCsrfToken(found && found !== 'demo' ? found.csrf_token : null)
      return found
    },
  })
  const { mutate: leave } = useMutation({
    mutationFn: logout,
    onSettled: () => {
      setCsrfToken(null)
      client.clear() // rien d'un compte ne reste pour le suivant
      client.setQueryData(SESSION_KEY, null)
    },
  })

  useEffect(() => {
    setSessionLostHandler(() => {
      if (client.getQueryData(SESSION_KEY)) {
        setCsrfToken(null)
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
    }),
    [current, leave],
  )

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
          setCsrfToken(opened.csrf_token)
          client.setQueryData(SESSION_KEY, opened)
        }}
      />
    )
  }
  return <SessionContext value={state}>{children}</SessionContext>
}
