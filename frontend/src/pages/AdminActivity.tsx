import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useId, useState } from 'react'
import { getStatistics, listFeedback, markHandled, type FeedbackItem, type Result, type Statistics } from '../api/client'
import { ErrorBox } from '../components/ErrorBox'
import { ExampleForm } from '../components/ExampleForm'
import { useNotice } from '../components/Notice'
import { ResultChart } from '../components/ResultChart'
import { ResultTable } from '../components/ResultTable'
import { SqlBlock } from '../components/SqlBlock'
import type { ChartSpec } from '../lib/chart'
import { MISSING, plural } from '../lib/format'

const PERIODS = [7, 30, 90, 365]
const NUMBER = new Intl.NumberFormat('fr-FR', { maximumFractionDigits: 2 })
const PERCENT = new Intl.NumberFormat('fr-FR', { style: 'percent', maximumFractionDigits: 1 })
const DOLLARS = new Intl.NumberFormat('fr-FR', { style: 'currency', currency: 'USD', maximumFractionDigits: 4 })
const DATE = new Intl.DateTimeFormat('fr-FR', { dateStyle: 'short', timeStyle: 'short' })
const DAY = new Intl.DateTimeFormat('fr-FR', { dateStyle: 'long' })
const STATUS_CHART: ChartSpec = { type: 'bar', x: 'issue', y: 'questions', series: null }

function seconds(ms: number | null): string {
  return ms === null ? MISSING : `${NUMBER.format(ms / 1000)} s`
}

function outcomes(statistics: Statistics): Result {
  const rows: [string, number][] = [
    ['Réponse', statistics.repondues],
    ['Résultat vide', statistics.vides],
    ['Clarification', statistics.clarifications],
    ['Abstention', statistics.abstentions],
    ['Erreur', statistics.erreurs],
  ]
  return {
    columns: [
      { name: 'issue', type: 'text', unit: null },
      { name: 'questions', type: 'integer', unit: null },
    ],
    rows,
    row_count: rows.length,
    truncated: false,
  }
}

function Tiles({ statistics }: { statistics: Statistics }) {
  const tiles: [string, string][] = [
    ['Questions', NUMBER.format(statistics.questions)],
    ['Taux de succès', statistics.taux_succes === null ? MISSING : PERCENT.format(statistics.taux_succes)],
    ['Taux d’abstention', statistics.taux_abstention === null ? MISSING : PERCENT.format(statistics.taux_abstention)],
    ['Latence médiane (p50)', seconds(statistics.latence_p50_ms)],
    ['Latence p95', seconds(statistics.latence_p95_ms)],
    ['Coût', DOLLARS.format(statistics.cout_usd)],
    ['Retours négatifs à traiter', NUMBER.format(statistics.retours_negatifs_a_traiter)],
  ]
  return (
    <dl className="tiles">
      {tiles.map(([name, value]) => (
        <div key={name} className="box">
          <dt>{name}</dt>
          <dd>{value}</dd>
        </div>
      ))}
    </dl>
  )
}

const STATUS: Record<string, string> = {
  answered: 'Réponse',
  empty: 'Résultat vide',
  clarification: 'Demande de précision',
  abstention: 'Abstention',
  error: 'Erreur',
}

function Feedback({ item, flagged, say }: { item: FeedbackItem; flagged: boolean; say: (text: string) => void }) {
  const client = useQueryClient()
  const [editing, setEditing] = useState(false)
  const handle = useMutation({
    mutationFn: () => markHandled(item.request_id),
    onSuccess: () => {
      say('Retour traité.')
      return client.invalidateQueries({ queryKey: ['admin'] })
    },
  })
  return (
    <li className="box">
      <h3>{item.question}</h3>
      <p className="note">{STATUS[item.statut] ?? item.statut}, retour donné le {DATE.format(new Date(item.cree_le))}</p>
      {item.commentaire && (
        <p>
          <strong>Commentaire :</strong> {item.commentaire}
        </p>
      )}
      {item.sql && <SqlBlock sql={item.sql} />}
      {editing ? (
        <ExampleForm
          initial={{ question: item.question, sql: item.sql ?? '', requestId: item.request_id, flagged }}
          onClose={(saved) => {
            setEditing(false)
            say(saved ? 'Exemple enregistré, retour traité.' : 'Saisie annulée.')
          }}
        />
      ) : (
        <div className="toolbar">
          <button
            type="button"
            className="secondary"
            aria-label={`En faire un exemple : ${item.question}`}
            onClick={() => {
              setEditing(true)
            }}
          >
            En faire un exemple
          </button>
          <button
            type="button"
            className="secondary"
            aria-label={`Marquer comme traité : ${item.question}`}
            onClick={() => {
              if (!handle.isPending) {
                handle.mutate()
              }
            }}
          >
            Marquer comme traité
          </button>
        </div>
      )}
      {handle.isError && (
        <p role="alert" className="error">
          {handle.error.message}
        </p>
      )}
    </li>
  )
}

/** Indicateurs d'usage et retours à traiter (F31, F43). */
export function AdminActivity() {
  const id = useId()
  const [notice, say] = useNotice()
  const [days, setDays] = useState(30)
  const [note, setNote] = useState<'-1' | '1'>('-1')
  const statistics = useQuery({ queryKey: ['admin', 'stats', days], queryFn: () => getStatistics(days) })
  const feedback = useQuery({ queryKey: ['admin', 'feedback', note], queryFn: () => listFeedback(note) })
  return (
    <>
      <section aria-label="Activité">
        <div className="inline-form">
          <label htmlFor={id}>Période</label>
          <select
            id={id}
            value={days}
            onChange={(event) => {
              setDays(Number(event.target.value))
            }}
          >
            {PERIODS.map((period) => (
              <option key={period} value={period}>
                {period} derniers jours
              </option>
            ))}
          </select>
        </div>
        {statistics.isPending && <p role="status">Chargement…</p>}
        {statistics.isError && <ErrorBox error={statistics.error} onRetry={() => void statistics.refetch()} />}
        {statistics.isSuccess && (
          <>
            <p className="note">Depuis le {DAY.format(new Date(statistics.data.depuis))}.</p>
            <Tiles statistics={statistics.data} />
            <p className="note">
              Succès : réponses et résultats vides, sur toutes les questions. Abstention : sur les questions sans erreur.
              Les retours à traiter sont comptés depuis le début.
            </p>
            {statistics.data.questions > 0 && (
              <div className="box">
                <h2>Issue des questions</h2>
                <ResultChart result={outcomes(statistics.data)} spec={STATUS_CHART} />
                <ResultTable result={outcomes(statistics.data)} caption="Issue des questions" />
              </div>
            )}
          </>
        )}
      </section>
      <section aria-label="Retours à traiter">
        <h2>Retours à traiter</h2>
        {notice}
        <div className="toolbar" role="group" aria-label="Type de retour">
          {(
            [
              ['-1', 'Négatifs'],
              ['1', 'Positifs'],
            ] as const
          ).map(([value, name]) => (
            <button
              key={value}
              type="button"
              className={note === value ? undefined : 'secondary'}
              aria-pressed={note === value}
              onClick={() => {
                setNote(value)
              }}
            >
              {name}
            </button>
          ))}
        </div>
        {feedback.isPending && <p role="status">Chargement…</p>}
        {feedback.isError && <ErrorBox error={feedback.error} onRetry={() => void feedback.refetch()} />}
        {feedback.isSuccess && (
          <>
            <p role="status">
              {feedback.data.length === 0
                ? 'Aucun retour à traiter.'
                : plural(feedback.data.length, 'retour affiché', 'retours affichés')}
            </p>
            <ul className="plain-list">
              {feedback.data.map((item) => (
                <Feedback key={item.request_id} item={item} flagged={note === '-1'} say={say} />
              ))}
            </ul>
          </>
        )}
      </section>
    </>
  )
}
