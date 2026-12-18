import { useMutation, useQueryClient } from '@tanstack/react-query'
import { useEffect, useId, useRef, useState, type SubmitEvent } from 'react'
import { createExample, updateExample } from '../api/client'

export interface ExampleDraft {
  question: string
  sql: string
  /** Exemple à corriger ; sinon, un nouveau. */
  id?: number
  /** Réponse du journal à promouvoir : son retour sera marqué comme traité. */
  requestId?: string
  /** Requête signalée comme fausse par un utilisateur. */
  flagged?: boolean
}

/** Question et requête d'un exemple ; le serveur valide et exécute le SQL avant d'enregistrer (F44). */
export function ExampleForm({ initial, onClose }: { initial: ExampleDraft; onClose: (saved: boolean) => void }) {
  const client = useQueryClient()
  const id = useId()
  const first = useRef<HTMLInputElement>(null)
  const [question, setQuestion] = useState(initial.question)
  const [sql, setSql] = useState(initial.sql)
  useEffect(() => {
    first.current?.focus()
  }, [])
  const save = useMutation({
    mutationFn: () =>
      initial.id === undefined
        ? createExample({ question, sql, request_id: initial.requestId ?? null })
        : updateExample(initial.id, { question, sql }),
    onSuccess: () => {
      void client.invalidateQueries({ queryKey: ['admin'] })
      onClose(true)
    },
  })

  function submit(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault()
    if (!save.isPending) {
      save.mutate()
    }
  }

  return (
    <form onSubmit={submit} className="panel">
      <label htmlFor={`${id}-question`}>Question</label>
      <input
        ref={first}
        id={`${id}-question`}
        required
        minLength={3}
        maxLength={500}
        value={question}
        onChange={(event) => {
          setQuestion(event.target.value)
        }}
      />
      <label htmlFor={`${id}-sql`}>Requête SQL</label>
      <textarea
        id={`${id}-sql`}
        className="code"
        required
        rows={8}
        spellCheck={false}
        value={sql}
        onChange={(event) => {
          setSql(event.target.value)
        }}
      />
      {initial.flagged && (
        <p className="box warnings">Cette réponse a été jugée mauvaise : corrigez la requête avant d’enregistrer.</p>
      )}
      <p className="note">
        Retirez toute donnée personnelle : l’exemple est conservé sans limite de durée et envoyé au modèle de langage
        avec les questions proches. L’API vérifie que la requête s’exécute en lecture seule, pas qu’elle est juste.
      </p>
      {save.isError && (
        <p role="alert" className="error">
          {save.error.message}
        </p>
      )}
      <div className="toolbar">
        <button type="submit">{save.isPending ? 'Vérification…' : 'Enregistrer l’exemple'}</button>
        <button
          type="button"
          className="secondary"
          onClick={() => {
            onClose(false)
          }}
        >
          Annuler
        </button>
      </div>
    </form>
  )
}
