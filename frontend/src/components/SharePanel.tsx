import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useId, useState, type SubmitEvent } from 'react'
import { addShare, listShares, removeShare } from '../api/client'

/** Partage en lecture avec d'autres comptes (F37). */
export function SharePanel({ dashboardId, canAdd }: { dashboardId: string; canAdd: boolean }) {
  const client = useQueryClient()
  const id = useId()
  const [email, setEmail] = useState('')
  const key = ['shares', dashboardId]
  const shares = useQuery({ queryKey: key, queryFn: () => listShares(dashboardId) })
  const add = useMutation({
    mutationFn: (address: string) => addShare(dashboardId, address),
    onSuccess: () => {
      setEmail('')
      return client.invalidateQueries({ queryKey: key })
    },
  })
  const remove = useMutation({
    mutationFn: (user: number) => removeShare(dashboardId, user),
    onSettled: () => client.invalidateQueries({ queryKey: key }),
  })
  const error = add.error ?? remove.error ?? shares.error

  function submit(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault()
    if (!add.isPending) {
      add.mutate(email.trim())
    }
  }

  return (
    <section className="panel" aria-label="Partage">
      <h2>Partage en lecture</h2>
      {shares.isSuccess && shares.data.length === 0 && <p className="note">Ce tableau n’est partagé avec personne.</p>}
      <ul>
        {shares.data?.map((share) => (
          <li key={share.utilisateur_id}>
            {share.nom ? `${share.nom} (${share.email})` : share.email}{' '}
            <button
              type="button"
              className="secondary"
              aria-label={`Ne plus partager avec ${share.email}`}
              onClick={() => {
                remove.mutate(share.utilisateur_id)
              }}
            >
              Retirer
            </button>
          </li>
        ))}
      </ul>
      {canAdd && (
        <form onSubmit={submit} className="inline-form">
          <label htmlFor={id}>Adresse du compte</label>
          <input
            id={id}
            type="email"
            required
            autoComplete="off"
            value={email}
            onChange={(event) => {
              setEmail(event.target.value)
            }}
          />
          <button type="submit">Partager</button>
        </form>
      )}
      {error && (
        <p role="alert" className="error">
          {error.message}
        </p>
      )}
    </section>
  )
}
