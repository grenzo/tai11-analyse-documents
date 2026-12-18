import { useMutation } from '@tanstack/react-query'
import { useId, useState, type SubmitEvent } from 'react'
import { sendFeedback } from '../api/client'

/** Retour 👍/👎, avec une correction facultative quand la réponse ne convient pas (F31). */
export function Feedback({ requestId }: { requestId: string }) {
  const [correcting, setCorrecting] = useState(false)
  const [comment, setComment] = useState('')
  const id = useId()
  const feedback = useMutation({
    mutationFn: (body: { note: -1 | 1; commentaire: string }) => sendFeedback(requestId, body),
  })

  if (feedback.isSuccess) {
    return (
      <p role="status" className="note">
        Merci, votre retour est enregistré.
      </p>
    )
  }

  function submit(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault()
    feedback.mutate({ note: -1, commentaire: comment.trim() })
  }

  return (
    <div className="feedback">
      <span>Cette réponse vous aide-t-elle ?</span>
      <button
        type="button"
        className="secondary"
        disabled={feedback.isPending}
        onClick={() => {
          feedback.mutate({ note: 1, commentaire: '' })
        }}
      >
        <span aria-hidden="true">👍</span> Oui
      </button>
      <button
        type="button"
        className="secondary"
        aria-expanded={correcting}
        disabled={feedback.isPending}
        onClick={() => {
          setCorrecting(!correcting)
        }}
      >
        <span aria-hidden="true">👎</span> Non
      </button>
      {correcting && (
        <form onSubmit={submit} className="feedback__form">
          <label htmlFor={id}>Que fallait-il répondre ? (facultatif)</label>
          <textarea
            id={id}
            rows={2}
            maxLength={1000}
            value={comment}
            onChange={(event) => {
              setComment(event.target.value)
            }}
          />
          <button type="submit" disabled={feedback.isPending}>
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
