import { useMutation } from '@tanstack/react-query'
import { useId, useState, type SubmitEvent } from 'react'
import { login, type Session } from '../api/client'

export function LoginPage({
  notice,
  onLogin,
}: {
  notice: string | null
  onLogin: (session: Session) => void
}) {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const id = useId()
  const connect = useMutation({
    mutationFn: login,
    onSuccess: onLogin,
    gcTime: 0, // le mot de passe ne reste pas dans le cache des mutations
  })

  function submit(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault()
    connect.mutate({ email: email.trim(), password })
  }

  return (
    <main className="login">
      <h1>Connexion</h1>
      <p>Questions sur les fiches CTI et DEFI des écoles d’ingénieurs.</p>
      {notice && <p role="status">{notice}</p>}
      <form onSubmit={submit}>
        <label htmlFor={`${id}-email`}>Adresse électronique</label>
        <input
          id={`${id}-email`}
          type="email"
          autoComplete="username"
          required
          value={email}
          onChange={(event) => {
            setEmail(event.target.value)
          }}
        />
        <label htmlFor={`${id}-password`}>Mot de passe</label>
        <input
          id={`${id}-password`}
          type="password"
          autoComplete="current-password"
          required
          value={password}
          onChange={(event) => {
            setPassword(event.target.value)
          }}
        />
        {connect.isError && (
          <p role="alert" className="error">
            {connect.error.message}
          </p>
        )}
        <button type="submit" disabled={connect.isPending}>
          {connect.isPending ? 'Connexion…' : 'Se connecter'}
        </button>
      </form>
      <p className="note">Les comptes sont créés par un administrateur.</p>
    </main>
  )
}
