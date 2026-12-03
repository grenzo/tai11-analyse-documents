// Squelette de la page Question et réponse (phase 2) : il vérifie la chaîne
// interface → API → moteur. La page complète (confiance, sources, graphique,
// SQL, retours) est l'objet du lot B2, en phase 6.
import { useMutation, useQuery } from '@tanstack/react-query'
import { useId, useState, type SubmitEvent } from 'react'
import { askQuestion, getHealth, type QuestionResponse } from './api/client'

const STATUS_LABELS: Record<QuestionResponse['status'], string> = {
  answered: 'Réponse',
  empty: 'Résultat vide',
  clarification: 'Précision demandée',
  abstention: 'Pas de réponse possible',
}

function HealthStatus() {
  const health = useQuery({ queryKey: ['health'], queryFn: getHealth })
  if (health.isPending) {
    return <p className="health">Connexion à l'API…</p>
  }
  if (health.isError) {
    return <p className="health health--down">API injoignable</p>
  }
  return <p className="health health--up">API disponible (contrat {health.data.contract})</p>
}

function Answer({ response }: { response: QuestionResponse }) {
  return (
    <section className="answer" aria-labelledby="answer-title">
      <h2 id="answer-title">{STATUS_LABELS[response.status]}</h2>
      <p>
        <strong>Ce que j'ai compris :</strong> {response.interpretation}
      </p>
      {response.result && (
        <p>
          {response.result.row_count} ligne{response.result.row_count > 1 ? 's' : ''} de résultat
        </p>
      )}
      {response.clarification && (
        <>
          <p>{response.clarification.question}</p>
          <ul>
            {response.clarification.options.map((option) => (
              <li key={option}>{option}</li>
            ))}
          </ul>
        </>
      )}
      {response.abstention && <p>{response.abstention.message}</p>}
      {response.warnings.map((warning) => (
        <p key={warning.code} className="warning">
          {warning.message}
        </p>
      ))}
    </section>
  )
}

export default function App() {
  const [question, setQuestion] = useState('')
  const fieldId = useId()
  const ask = useMutation({ mutationFn: askQuestion })

  function submit(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault()
    const trimmed = question.trim()
    if (trimmed) {
      ask.mutate({ question: trimmed })
    }
  }

  return (
    <main className="page">
      <header>
        <h1>Questions sur les fiches CTI et DEFI</h1>
        <HealthStatus />
      </header>
      <form onSubmit={submit} className="question-form">
        <label htmlFor={fieldId}>Votre question</label>
        <textarea
          id={fieldId}
          value={question}
          onChange={(event) => {
            setQuestion(event.target.value)
          }}
          maxLength={1000}
          rows={3}
          placeholder="Ex. : Combien d'enseignants-chercheurs permanents à Polytech Marseille en 2026 ?"
        />
        <button type="submit" disabled={ask.isPending || !question.trim()}>
          {ask.isPending ? 'Recherche en cours…' : 'Poser la question'}
        </button>
      </form>
      {ask.isError && (
        <p role="alert" className="error">
          {ask.error.message}
        </p>
      )}
      {ask.isSuccess && <Answer response={ask.data} />}
    </main>
  )
}
