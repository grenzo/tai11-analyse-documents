import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useEffect, useId, useRef, useState, type KeyboardEvent, type SubmitEvent } from 'react'
import { deleteWidget, updateWidget, widgetData, type DashboardDetail, type Widget } from '../api/client'
import { effectiveSpec, initialSpec, prepare, type ChartSpec } from '../lib/chart'
import { replayDelay, replaySlot, retryReplay } from '../lib/dashboards'
import { download, fileName, toCsv } from '../lib/download'
import { COLUMNS, type Move } from '../lib/layout'
import type { WidgetSize } from './DashboardGrid'
import { ChartSettings, ResultChart } from './ResultChart'
import { ResultTable } from './ResultTable'
import { Sources } from './Sources'
import { SqlBlock } from './SqlBlock'
import { Warnings } from './Warnings'

const TIME = new Intl.DateTimeFormat('fr-FR', { dateStyle: 'short', timeStyle: 'short' })
const MOVES: [Move, string, string][] = [
  ['left', '←', 'Déplacer à gauche'],
  ['right', '→', 'Déplacer à droite'],
  ['up', '↑', 'Monter'],
  ['down', '↓', 'Descendre'],
  ['narrower', '− large', 'Moins large'],
  ['wider', '+ large', 'Plus large'],
  ['shorter', '− haut', 'Moins haut'],
  ['taller', '+ haut', 'Plus haut'],
]

interface Draft {
  titre: string
  spec: ChartSpec | null
}

/** Réponse épinglée, rejouée sur les données actuelles (F35) avec les filtres du tableau (F36). */
export function WidgetCard({
  dashboardId,
  widget,
  query,
  editable,
  size,
  onMove,
  onRemoved,
}: {
  dashboardId: string
  widget: Widget
  query: string
  editable: boolean
  size: WidgetSize
  onMove: (move: Move) => void
  onRemoved: () => void
}) {
  const client = useQueryClient()
  const id = useId()
  const [menu, setMenu] = useState(false)
  const [draft, setDraft] = useState<Draft | null>(null)
  const actions = useRef<HTMLButtonElement>(null)
  const titleField = useRef<HTMLInputElement>(null)
  const editing = draft !== null
  useEffect(() => {
    if (editing) {
      titleField.current?.focus()
    }
  }, [editing])
  const data = useQuery({
    queryKey: ['widget', dashboardId, widget.id, query],
    // Un filtre changé ou une page quittée abandonne les rejeux en attente.
    queryFn: ({ signal }) => replaySlot(() => widgetData(dashboardId, widget.id, query, signal), signal),
    staleTime: 60_000,
    refetchOnWindowFocus: false,
    refetchOnReconnect: false,
    retry: retryReplay,
    retryDelay: replayDelay,
  })

  function change(update: (widgets: Widget[]) => Widget[]) {
    client.setQueryData<DashboardDetail>(['dashboard', dashboardId], (board) =>
      board ? { ...board, widgets: update(board.widgets) } : board,
    )
  }
  const save = useMutation({
    mutationFn: (body: Draft) =>
      updateWidget(dashboardId, widget.id, { titre: body.titre.trim() || null, graphique: body.spec }),
    onSuccess: ({ titre, graphique }) => {
      change((widgets) => widgets.map((other) => (other.id === widget.id ? { ...other, titre, graphique } : other)))
      closeEditor()
    },
  })
  const remove = useMutation({
    mutationFn: () => deleteWidget(dashboardId, widget.id),
    onSuccess: () => {
      change((widgets) => widgets.filter((other) => other.id !== widget.id))
      onRemoved()
      void client.invalidateQueries({ queryKey: ['dashboards'] })
    },
  })

  const result = data.data?.result
  const pinned = result ? initialSpec(result, widget.graphique) : null
  const spec = draft?.spec ?? pinned
  const shown = result && spec ? effectiveSpec(result, spec) : null
  const drawn = result && shown && shown.type !== 'table' && shown.type !== 'kpi'
  const tableOnly = shown?.type === 'table' || (drawn && 'problem' in prepare(result, shown))
  const warnings = [...(data.data?.warnings ?? [])]
  if (widget.niveau_confiance === 'faible') {
    warnings.unshift({ code: 'low_confidence', message: 'Confiance faible au moment de l’épinglage.' })
  }
  const onTheRight = widget.x + widget.largeur / 2 > COLUMNS / 2 // le panneau s'ouvre vers le centre

  // Le focus revient au bouton du widget au lieu de se perdre en haut de la page (NF15).
  function closeEditor() {
    setDraft(null)
    actions.current?.focus()
  }

  function closeOnEscape(event: KeyboardEvent) {
    if (event.key === 'Escape') {
      setMenu(false)
      actions.current?.focus()
    }
  }

  function submit(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault()
    if (draft && !save.isPending) {
      save.mutate(draft)
    }
  }

  function action(name: string, run: () => void, disabled = false) {
    return (
      <button
        type="button"
        className="secondary"
        disabled={disabled}
        onKeyDown={closeOnEscape}
        onClick={() => {
          setMenu(false)
          actions.current?.focus()
          run()
        }}
      >
        {name}
      </button>
    )
  }

  return (
    <article className="widget" aria-labelledby={`${id}-title`} aria-busy={data.isFetching}>
      <header className="widget__header">
        <h2 id={`${id}-title`} className={editable ? 'widget__handle' : undefined}>
          {widget.titre}
        </h2>
        <div
          className="menu"
          data-export="non"
          onBlur={(event) => {
            if (!event.currentTarget.contains(event.relatedTarget)) {
              setMenu(false)
            }
          }}
        >
          <button
            ref={actions}
            type="button"
            className="secondary"
            aria-expanded={menu}
            aria-label={`Actions : ${widget.titre}`}
            onKeyDown={closeOnEscape}
            onClick={() => {
              setMenu(!menu)
            }}
          >
            ⋯
          </button>
          {menu && (
            <div className="menu__list">
              {action('Actualiser', () => void data.refetch())}
              {action(
                'Exporter en CSV',
                () => {
                  if (result && data.data) {
                    const filtered = data.data.filters_applied.length > 0 ? '-filtre' : ''
                    const ignored = data.data.filters_ignored.length > 0 ? '-filtre-ignore' : ''
                    download(`${fileName(widget.titre)}${filtered}${ignored}.csv`, new Blob([toCsv(result)], { type: 'text/csv' }))
                  }
                },
                !result || data.isError, // jamais d'anciens chiffres après un échec
              )}
              {editable &&
                action('Modifier', () => {
                  setDraft({ titre: widget.titre, spec: null })
                })}
              {editable &&
                action('Retirer', () => {
                  if (window.confirm(`Retirer « ${widget.titre} » de ce tableau ?`)) {
                    remove.mutate()
                  }
                })}
            </div>
          )}
        </div>
      </header>

      {draft && (
        <form onSubmit={submit} className={`panel widget__edit${onTheRight ? ' widget__edit--right' : ''}`} data-export="non">
          <label htmlFor={`${id}-name`}>Titre</label>
          <input
            ref={titleField}
            id={`${id}-name`}
            required
            maxLength={200}
            value={draft.titre}
            onChange={(event) => {
              setDraft({ ...draft, titre: event.target.value })
            }}
          />
          {result && spec && (
            <ChartSettings
              result={result}
              spec={spec}
              onChange={(next) => {
                setDraft({ ...draft, spec: next })
              }}
            />
          )}
          {!size.stacked && (
          <div className="toolbar" role="group" aria-label="Position et taille">
            {MOVES.map(([move, sign, name]) => (
              <button
                key={move}
                type="button"
                className="secondary"
                aria-label={name}
                title={name}
                onClick={() => {
                  onMove(move)
                }}
              >
                {sign}
              </button>
            ))}
          </div>
          )}
          <div className="toolbar">
            <button type="submit">Enregistrer</button>
            <button
              type="button"
              className="secondary"
              onClick={closeEditor}
            >
              Annuler
            </button>
          </div>
        </form>
      )}
      <div className="widget__body">
        {(save.error ?? remove.error) && (
          <p role="alert" className="error">
            {(save.error ?? remove.error)?.message}
          </p>
        )}
        {data.isPending && <p className="note">Calcul en cours…</p>}
        {data.isError && (
          <div role="alert" className="error">
            <p>{data.error.message}</p>
            <button type="button" className="secondary" onClick={() => void data.refetch()}>
              Réessayer
            </button>
          </div>
        )}
        {data.isSuccess && shown && (
          <>
            {/* Le chiffre d'un indicateur passe avant ses réserves : le widget est petit. */}
            {shown.type !== 'kpi' && <Warnings warnings={warnings} />}
            {data.data.result.rows.length === 0 && <p>Aucune donnée.</p>}
            <ResultChart result={data.data.result} spec={shown} size={size} />
            {shown.type === 'kpi' && <Warnings warnings={warnings} />}
            {tableOnly && data.data.result.rows.length > 0 && (
              <ResultTable result={data.data.result} caption={widget.titre} />
            )}
            <p className="note">
              Calculé le {TIME.format(data.dataUpdatedAt)}
              {widget.niveau_confiance && `, confiance ${widget.niveau_confiance} à l’épinglage`}
            </p>
            <details className="widget__more" data-export="non">
              <summary>Données, sources et requête</summary>
              <p>
                <strong>Question :</strong> {widget.question}
              </p>
              {!tableOnly && <ResultTable result={data.data.result} caption={widget.titre} />}
              {data.data.sources.length > 0 && <Sources sources={data.data.sources} />}
              <SqlBlock sql={widget.sql} />
            </details>
          </>
        )}
      </div>
    </article>
  )
}
