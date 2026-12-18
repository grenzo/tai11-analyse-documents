import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useEffect, useId, useRef, useState, type SubmitEvent } from 'react'
import { createDashboard, listDashboards, type Dashboard } from '../api/client'
import { ErrorBox } from '../components/ErrorBox'
import { plural } from '../lib/format'
import { dashboardHref } from '../lib/route'
import { canEdit, useSession } from '../session'
import { DashboardView } from './DashboardView'

const DAY = new Intl.DateTimeFormat('fr-FR', { dateStyle: 'medium' })

function Boards({ title, boards, empty }: { title: string; boards: Dashboard[]; empty: string }) {
  return (
    <section aria-label={title}>
      <h2>{title}</h2>
      {boards.length === 0 && <p className="note">{empty}</p>}
      <ul className="boards">
        {boards.map((board) => (
          <li key={board.id} className="box">
            <a href={dashboardHref(board.id)}>{board.titre}</a>
            <span className="note">
              {plural(board.nb_widgets, 'widget', 'widgets')}, modifié le {DAY.format(new Date(board.modifie_le))}
              {board.a_moi ? '' : `, partagé par ${board.proprietaire}`}
            </span>
          </li>
        ))}
      </ul>
    </section>
  )
}

function DashboardList() {
  const { session } = useSession()
  const client = useQueryClient()
  const id = useId()
  const heading = useRef<HTMLHeadingElement>(null)
  const [name, setName] = useState('')
  const boards = useQuery({ queryKey: ['dashboards'], queryFn: listDashboards })
  const create = useMutation({ mutationFn: createDashboard })

  useEffect(() => {
    heading.current?.focus() // changement de page annoncé aux lecteurs d'écran
  }, [])

  function submit(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault()
    if (!create.isPending) {
      create.mutate(name.trim(), {
        // Ici et non dans useMutation : sans effet si la page est fermée avant la réponse.
        onSuccess: (board) => {
          client.setQueryData(['dashboard', board.id], board)
          void client.invalidateQueries({ queryKey: ['dashboards'] })
          window.location.hash = dashboardHref(board.id)
        },
      })
    }
  }

  return (
    <>
      <h1 ref={heading} tabIndex={-1}>
        Tableaux de bord
      </h1>
      {canEdit(session) && (
        <form onSubmit={submit} className="inline-form">
          <label htmlFor={id}>Nouveau tableau</label>
          <input
            id={id}
            required
            maxLength={120}
            value={name}
            onChange={(event) => {
              setName(event.target.value)
            }}
          />
          <button type="submit">Créer</button>
          {create.isError && (
            <p role="alert" className="error">
              {create.error.message}
            </p>
          )}
        </form>
      )}
      {boards.isPending && <p role="status">Chargement…</p>}
      {boards.isError && <ErrorBox error={boards.error} onRetry={() => void boards.refetch()} />}
      {boards.isSuccess && (
        <>
          {/* Redevenu lecteur, un propriétaire peut encore supprimer et ne plus partager (ADR 0008). */}
          {(canEdit(session) || boards.data.some((board) => board.a_moi)) && (
            <Boards
              title="Mes tableaux"
              boards={boards.data.filter((board) => board.a_moi)}
              empty="Aucun tableau pour l’instant : posez une question, puis épinglez la réponse."
            />
          )}
          <Boards
            title="Partagés avec moi"
            boards={boards.data.filter((board) => !board.a_moi)}
            empty="Personne n’a partagé de tableau avec vous."
          />
        </>
      )}
    </>
  )
}

export default function DashboardsPage({ id }: { id: string | null }) {
  return id === null ? <DashboardList /> : <DashboardView key={id} id={id} />
}
