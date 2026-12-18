import { useMutation } from '@tanstack/react-query'
import { useId, useRef, useState, type SubmitEvent } from 'react'
import { sendFeedback } from '../api/client'

interface Note {
  note: -1 | 1
  commentaire: string
}

/** Retour 👍/👎, enregistré dès le clic ; un 👎 peut ensuite recevoir une correction (F31). */
export function Feedback({ requestId }: { requestId: string }) {
  const [sent, setSent] = useState<Note | null>(null)
  const [comment, setComment] = useState('')
  const thanks = useRef<HTMLParagraphElement>(null)
  const id = useId()
  const feedback = useMutation({
    mutationFn: (body: Note) => sendFeedback(requestId, body),
    onSuccess: (_, body) => {
      if (body.commentaire) {
        thanks.current?.focus() // le formulaire disparaît : le clavier ne repart pas du haut
      }
      setSent(body)
    },
  })

  function send(body: Note) {
    if (!feedback.isPending) {
      feedback.mutate(body) // un nouveau retour remplace le précédent
    }
  }

  function submit(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault()
    if (comment.trim()) {
      send({ note: -1, commentaire: comment.trim() })
    }
  }

  return (
    <div className="feedback">
      <span>Cette réponse vous aide-t-elle ?</span>
      <button
        type="button"
        className="secondary"
        aria-pressed={sent?.note === 1}
        onClick={() => {
          send({ note: 1, commentaire: '' })
        }}
      >
        <span aria-hidden="true">👍</span> Oui
      </button>
      <button
        type="button"
        className="secondary"
        aria-pressed={sent?.note === -1}
        onClick={() => {
          send({ note: -1, commentaire: '' })
        }}
      >
        <span aria-hidden="true">👎</span> Non
      </button>
      <p role="status" ref={thanks} tabIndex={-1} className="note">
        {sent && (sent.commentaire ? 'Merci, votre correction est enregistrée.' : 'Merci, votre retour est enregistré.')}
      </p>
      {sent?.note === -1 && !sent.commentaire && (
        <form onSubmit={submit} className="feedback__form">
          <label htmlFor={id}>Que fallait-il répondre ? (facultatif)</label>
          <textarea
            id={id}
            rows={2}
            maxLength={1000}
            value={comment}
            aria-describedby={`${id}-help`}
            onChange={(event) => {
              setComment(event.target.value)
            }}
          />
          <p id={`${id}-help`} className="note">
            Un administrateur lira cette correction. Ne saisissez pas de données personnelles.
          </p>
          <button type="submit" disabled={!comment.trim()}>
            Envoyer
          </button>
        </form>
      )}
      {feedback.isError && (
        <p role="alert" className="error">
          {feedback.error.message}
        </p>
      )}
    </div>
  )
}
