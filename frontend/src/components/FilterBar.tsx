import { useQuery } from '@tanstack/react-query'
import { useState, type SubmitEvent } from 'react'
import { listDocuments } from '../api/client'
import {
  describeFilters,
  filterChoices,
  MAX_CAMPAIGNS,
  MAX_SCHOOLS,
  NO_FILTERS,
  SOURCES,
  toQuery,
  type Filters,
  type SourceCode,
} from '../lib/dashboards'

function toggled<T>(values: T[], value: T): T[] {
  return values.includes(value) ? values.filter((other) => other !== value) : [...values, value]
}

function Check({ label, checked, onChange }: { label: string; checked: boolean; onChange: () => void }) {
  return (
    <label className="check">
      <input type="checkbox" checked={checked} onChange={onChange} /> {label}
    </label>
  )
}

/** Filtres appliqués à tous les widgets compatibles (F36), d'un coup : chaque envoi rejoue tout. */
export function FilterBar({ filters, onApply }: { filters: Filters; onApply: (filters: Filters) => void }) {
  const [draft, setDraft] = useState(filters)
  const documents = useQuery({ queryKey: ['documents'], queryFn: listDocuments, staleTime: 60_000 })
  const choices = filterChoices(documents.data?.documents ?? [])
  const active = describeFilters(filters)
  const tooMany = draft.ecoles.length > MAX_SCHOOLS || draft.campagnes.length > MAX_CAMPAIGNS

  function submit(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault()
    onApply(draft)
  }

  return (
    <details className="filters">
      <summary>Filtres{active ? ` : ${active}` : ''}</summary>
      <form onSubmit={submit}>
        <Check
          label="Réseau Polytech seulement"
          checked={draft.reseau}
          onChange={() => {
            setDraft({ ...draft, reseau: !draft.reseau })
          }}
        />
        <fieldset>
          <legend>Campagnes</legend>
          {choices.campagnes.map((campagne) => (
            <Check
              key={campagne}
              label={String(campagne)}
              checked={draft.campagnes.includes(campagne)}
              onChange={() => {
                setDraft({ ...draft, campagnes: toggled(draft.campagnes, campagne) })
              }}
            />
          ))}
        </fieldset>
        <fieldset>
          <legend>Sources</legend>
          {(Object.keys(SOURCES) as SourceCode[]).map((source) => (
            <Check
              key={source}
              label={SOURCES[source]}
              checked={draft.sources.includes(source)}
              onChange={() => {
                setDraft({ ...draft, sources: toggled(draft.sources, source) })
              }}
            />
          ))}
        </fieldset>
        <fieldset>
          <legend>Écoles</legend>
          {choices.ecoles.map((ecole) => (
            <Check
              key={ecole}
              label={ecole}
              checked={draft.ecoles.includes(ecole)}
              onChange={() => {
                setDraft({ ...draft, ecoles: toggled(draft.ecoles, ecole) })
              }}
            />
          ))}
        </fieldset>
        {documents.isError && (
          <p role="alert" className="error">
            Les écoles et les campagnes n’ont pas pu être chargées. {documents.error.message}
          </p>
        )}
        {tooMany && (
          <p role="alert" className="error">
            Au plus {MAX_SCHOOLS} écoles et {MAX_CAMPAIGNS} campagnes à la fois. Sans case cochée, toutes sont gardées.
          </p>
        )}
        <div className="toolbar">
          <button type="submit" disabled={tooMany || toQuery(draft) === toQuery(filters)}>
            Appliquer
          </button>
          <button
            type="button"
            className="secondary"
            onClick={() => {
              setDraft(NO_FILTERS)
              onApply(NO_FILTERS)
            }}
          >
            Effacer
          </button>
        </div>
      </form>
    </details>
  )
}
