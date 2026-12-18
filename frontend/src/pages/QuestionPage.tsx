import { useMutation } from '@tanstack/react-query'
import { useEffect, useId, useRef, useState, type SubmitEvent } from 'react'
import { askQuestion } from '../api/client'
import { Answer } from '../components/Answer'
import { ErrorBox } from '../components/ErrorBox'
import { readDraft, saveDraft, useSession } from '../session'

const MAX_LENGTH = 1000
const EXAMPLES = [
  'Combien d’enseignants-chercheurs permanents à Polytech Marseille en 2026 ?',
  'Quelles sont les trois écoles Polytech qui ont le plus d’enseignants-chercheurs en 2026 ?',
  'Quel est le taux d’emploi à 6 mois des diplômés de Polytech Nice ?',
]

export function QuestionPage() {
  const { session } = useSession()
  const user = session?.user.id ?? null
  const [question, setQuestion] = useState(() => readDraft(user))
  const fieldId = useId()
  const field = useRef<HTMLTextAreaElement>(null)
  const outcome = useRef<HTMLDivElement>(null)
  const ask = useMutation({ mutationFn: (text: string) => askQuestion({ question: text }) })
  const done = ask.isSuccess || ask.isError

  useEffect(() => {
    const typing = document.activeElement === field.current && field.current?.value !== ask.variables
    if (done && !typing) {
      outcome.current?.querySelector('h2')?.focus() // la réponse est annoncée, et le clavier repart de là
    }
  }, [done, ask.submittedAt, ask.variables])

  function write(text: string) {
    setQuestion(text)
    saveDraft(user, text)
  }

  function send(text: string) {
    const trimmed = text.trim().slice(0, MAX_LENGTH)
    if (trimmed && !ask.isPending) {
      write(trimmed)
      ask.mutate(trimmed)
    }
  }

  function submit(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault()
    send(question)
  }

  return (
    <>
      <h1>Interroger les fiches CTI et DEFI</h1>
      <form onSubmit={submit} className="question-form">
        <label htmlFor={fieldId}>Votre question</label>
        <textarea
          ref={field}
          id={fieldId}
          value={question}
          rows={3}
          maxLength={MAX_LENGTH}
          aria-describedby={`${fieldId}-help`}
          onChange={(event) => {
            write(event.target.value)
          }}
          onKeyDown={(event) => {
            if (event.key === 'Enter' && !event.shiftKey && !event.nativeEvent.isComposing) {
              event.preventDefault()
              send(question)
            }
          }}
        />
        <p id={`${fieldId}-help`} className="note">
          Entrée pour envoyer, Maj + Entrée pour aller à la ligne. Ne saisissez pas de données personnelles.
        </p>
        <button type="submit" disabled={ask.isPending || !question.trim()}>
          {ask.isPending ? 'Recherche en cours…' : 'Poser la question'}
        </button>
      </form>

      {/* Zone d'annonce toujours présente : les lecteurs d'écran ne lisent que ses changements. */}
      <div role="status" className="outcome">
        {ask.isPending && (
          <div className="box loading">
            <span className="spinner" aria-hidden="true" />
            Je cherche dans les fiches. Une réponse demande en général quelques secondes.
          </div>
        )}
        {ask.isSuccess && <span className="visually-hidden">Réponse affichée.</span>}
      </div>
      <div ref={outcome}>
        {ask.isIdle && (
          <section aria-label="Exemples de questions">
            <h2>Par exemple</h2>
            <ul className="options">
              {EXAMPLES.map((example) => (
                <li key={example}>
                  <button
                    type="button"
                    className="secondary"
                    onClick={() => {
                      send(example)
                    }}
                  >
                    {example}
                  </button>
                </li>
              ))}
            </ul>
          </section>
        )}
        {ask.isError && (
          <ErrorBox
            error={ask.error}
            onRetry={() => {
              send(ask.variables)
            }}
          />
        )}
        {ask.isSuccess && (
          <Answer
            key={ask.data.meta.request_id}
            response={ask.data}
            onChoose={(option) => {
              const detail = ` Précision : ${option}`
              // Trop longue, la question est raccourcie, jamais la précision choisie.
              send(ask.data.question.slice(0, MAX_LENGTH - detail.length) + detail)
            }}
          />
        )}
      </div>
    </>
  )
}
