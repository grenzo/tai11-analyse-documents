import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useId, useState, type SubmitEvent } from 'react'
import { createDashboard, listDashboards, pinAnswer, type Dashboard } from '../api/client'
import type { ChartSpec } from '../lib/chart'
import { dashboardHref } from '../lib/route'

const NEW = 'nouveau'
const MAX_TITLE = 200

/** Épingle la réponse, avec le graphique affiché, dans un tableau nouveau ou existant (F33). */
export function Pin({ requestId, question, spec }: { requestId: string; question: string; spec: ChartSpec }) {
  const client = useQueryClient()
  const id = useId()
  const [open, setOpen] = useState(false)
  const [chosen, setChosen] = useState<string | null>(null)
  const [name, setName] = useState('')
  const [title, setTitle] = useState(question.slice(0, MAX_TITLE))
  const boards = useQuery({ queryKey: ['dashboards'], queryFn: listDashboards, enabled: open })
  const mine = boards.data?.filter((board) => board.a_moi) ?? []
  const known = chosen === NEW || mine.some((board) => board.id === chosen) // supprimé entre-temps ?
  const target = (known ? chosen : mine[0]?.id) ?? NEW

  const pin = useMutation({
    mutationFn: async (): Promise<Pick<Dashboard, 'id' | 'titre'>> => {
      let board = mine.find((candidate) => candidate.id === target)
      if (!board) {
        const created = await createDashboard(name.trim())
        board = created
        // Un nouvel essai ne crée pas un deuxième tableau.
        client.setQueryData<Dashboard[]>(['dashboards'], (boards) => [created, ...(boards ?? [])])
        setChosen(created.id)
      }
      await pinAnswer(board.id, { request_id: requestId, titre: title.trim() || null, graphique: spec })
      return board
    },
    onSuccess: (board) => {
      setOpen(false)
      void client.invalidateQueries({ queryKey: ['dashboards'] })
      void client.invalidateQueries({ queryKey: ['dashboard', board.id] })
    },
  })

  function submit(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault()
    if (!pin.isPending) {
      pin.mutate()
    }
  }

  return (
    <div className="pin">
      <button
        type="button"
        className="secondary"
        aria-expanded={open}
        onClick={() => {
          setOpen(!open)
        }}
      >
        <span aria-hidden="true">📌</span> Épingler
      </button>
      <span role="status">
        {pin.isSuccess && !open && (
          <>
            Réponse épinglée dans <a href={dashboardHref(pin.data.id)}>{pin.data.titre}</a>.
          </>
        )}
      </span>
      {open && (
        <form onSubmit={submit} className="panel">
          {boards.isPending && <p className="note">Chargement de vos tableaux…</p>}
          {boards.isError && (
            <p role="alert" className="error">
              {boards.error.message}
            </p>
          )}
          {boards.isSuccess && (
            <>
              <label htmlFor={`${id}-board`}>Tableau de bord</label>
              <select
                id={`${id}-board`}
                value={target}
                onChange={(event) => {
                  setChosen(event.target.value)
                }}
              >
                {mine.map((board) => (
                  <option key={board.id} value={board.id}>
                    {board.titre}
                  </option>
                ))}
                <option value={NEW}>Nouveau tableau…</option>
              </select>
              {target === NEW && (
                <>
                  <label htmlFor={`${id}-name`}>Nom du nouveau tableau</label>
                  <input
                    id={`${id}-name`}
                    required
                    maxLength={120}
                    value={name}
                    onChange={(event) => {
                      setName(event.target.value)
                    }}
                  />
                </>
              )}
              <label htmlFor={`${id}-title`}>Titre du widget</label>
              <input
                id={`${id}-title`}
                maxLength={MAX_TITLE}
                value={title}
                onChange={(event) => {
                  setTitle(event.target.value)
                }}
              />
              <button type="submit">{pin.isPending ? 'Épinglage…' : 'Épingler la réponse'}</button>
            </>
          )}
          {pin.isError && (
            <p role="alert" className="error">
              {pin.error.message}
            </p>
          )}
        </form>
      )}
    </div>
  )
}
