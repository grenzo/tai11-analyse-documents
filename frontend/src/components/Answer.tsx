import { useState } from 'react'
import type { QuestionResponse } from '../api/client'
import { initialSpec } from '../lib/chart'
import { canEdit, useSession } from '../session'
import { ConfidenceBadge } from './ConfidenceBadge'
import { Feedback } from './Feedback'
import { Pin } from './Pin'
import { ChartSettings, ResultChart } from './ResultChart'
import { ResultTable } from './ResultTable'
import { Sources } from './Sources'
import { SqlBlock } from './SqlBlock'
import { Warnings } from './Warnings'

const TITLES: Record<QuestionResponse['status'], string> = {
  answered: 'Réponse',
  empty: 'Aucune donnée trouvée',
  clarification: 'Une précision est nécessaire',
  abstention: 'Je ne peux pas répondre à cette question',
}

/** Réponse du moteur, sous ses quatre formes ; aucun chiffre sans requête exécutée (F30). */
export function Answer({
  response,
  onChoose,
}: {
  response: QuestionResponse
  onChoose: (option: string) => void
}) {
  const { session } = useSession()
  const { result, clarification, abstention, confidence } = response
  const [spec, setSpec] = useState(() => (result ? initialSpec(result, response.chart_suggestion) : null))
  return (
    <article className={`answer answer--${response.status}`} aria-labelledby="answer-title">
      <header className="answer__header">
        <h2 id="answer-title" tabIndex={-1}>{TITLES[response.status]}</h2>
        {confidence && result && <ConfidenceBadge confidence={confidence} />}
      </header>
      {response.interpretation !== abstention?.message && (
        <p className="understood">
          <strong>Ce que j’ai compris :</strong> {response.interpretation}
        </p>
      )}

      {abstention && <p>{abstention.message}</p>}
      {clarification && (
        <div>
          <p>{clarification.question}</p>
          <ul className="options">
            {clarification.options.map((option) => (
              <li key={option}>
                <button
                  type="button"
                  className="secondary"
                  onClick={() => {
                    onChoose(option)
                  }}
                >
                  {option}
                </button>
              </li>
            ))}
          </ul>
        </div>
      )}

      <Warnings warnings={response.warnings} />

      {result && spec && result.rows.length > 0 && (
        <>
          <ChartSettings result={result} spec={spec} onChange={setSpec} />
          <ResultChart result={result} spec={spec} />
          <ResultTable result={result} caption={response.interpretation} />
          {canEdit(session) && (
            <Pin requestId={response.meta.request_id} question={response.question} spec={spec} />
          )}
        </>
      )}

      {response.assumptions.length > 0 && (
        <section aria-label="Hypothèses">
          <h3>Hypothèses retenues</h3>
          <ul>
            {response.assumptions.map((assumption) => (
              <li key={assumption}>{assumption}</li>
            ))}
          </ul>
        </section>
      )}
      {response.sources.length > 0 && <Sources sources={response.sources} />}
      {response.sql && <SqlBlock sql={response.sql} />}
      {session && <Feedback requestId={response.meta.request_id} />}
    </article>
  )
}
