import { useIsFetching, useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useEffect, useId, useRef, useState, type SubmitEvent } from 'react'
import {
  deleteDashboard,
  getDashboard,
  renameDashboard,
  saveLayout,
  type DashboardDetail,
  type LayoutItem,
} from '../api/client'
import { DashboardGrid } from '../components/DashboardGrid'
import { ErrorBox } from '../components/ErrorBox'
import { FilterBar } from '../components/FilterBar'
import { SharePanel } from '../components/SharePanel'
import { WidgetCard } from '../components/WidgetCard'
import { describeFilters, NO_FILTERS, toQuery } from '../lib/dashboards'
import { downloadImage, fileName } from '../lib/download'
import { nudge, sameLayout } from '../lib/layout'
import { DASHBOARDS_HREF, QUESTION_HREF } from '../lib/route'
import { canEdit, useSession } from '../session'

function places(board: DashboardDetail): LayoutItem[] {
  return board.widgets.map(({ id, x, y, largeur, hauteur }) => ({ id, x, y, largeur, hauteur }))
}

function Board({ board }: { board: DashboardDetail }) {
  const { session } = useSession()
  const client = useQueryClient()
  const inputId = useId()
  const sheet = useRef<HTMLDivElement>(null)
  const heading = useRef<HTMLHeadingElement>(null)
  const [cut, setCut] = useState<string[]>([])
  const [filters, setFilters] = useState(NO_FILTERS)
  const [sharing, setSharing] = useState(false)
  const [name, setName] = useState<string | null>(null)
  const key = ['dashboard', board.id]
  const editable = board.a_moi && canEdit(session)
  const refreshing = useIsFetching({ queryKey: ['widget', board.id] }) > 0

  function change(update: Partial<DashboardDetail>) {
    client.setQueryData<DashboardDetail>(key, (current) => (current ? { ...current, ...update } : current))
  }
  useEffect(() => {
    heading.current?.focus() // changement de page annoncé aux lecteurs d'écran
  }, [])

  const arrange = useMutation({
    mutationKey: ['layout', board.id],
    scope: { id: `layout-${board.id}` }, // dans l'ordre des gestes
    mutationFn: (items: LayoutItem[]) => saveLayout(board.id, items),
    onMutate: async (items) => {
      await client.cancelQueries({ queryKey: key }) // une lecture en vol rendrait l'ancienne disposition
      client.setQueryData<DashboardDetail>(key, (current) =>
        current
          ? {
              ...current,
              widgets: current.widgets.map((widget) => ({ ...widget, ...items.find((item) => item.id === widget.id) })),
            }
          : current,
      )
    },
    onSettled: () => {
      if (client.isMutating({ mutationKey: ['layout', board.id] }) === 1) {
        void client.invalidateQueries({ queryKey: key }) // seulement après le dernier geste
      }
    },
  })
  const rename = useMutation({
    mutationFn: (titre: string) => renameDashboard(board.id, titre),
    onSuccess: ({ titre }) => {
      change({ titre })
      setName(null)
      return client.invalidateQueries({ queryKey: ['dashboards'] })
    },
  })
  const remove = useMutation({
    mutationFn: () => deleteDashboard(board.id),
    onSuccess: () => {
      window.location.hash = DASHBOARDS_HREF
      client.removeQueries({ queryKey: key })
      return client.invalidateQueries({ queryKey: ['dashboards'] })
    },
  })
  const picture = useMutation({
    mutationFn: async () => {
      if (sheet.current) {
        const bodies = [...sheet.current.querySelectorAll('.widget__body')]
        const hidden = bodies.filter((body) => body.scrollHeight > body.clientHeight + 1)
        setCut(hidden.map((body) => body.closest('article')?.querySelector('h2')?.textContent ?? ''))
        await downloadImage(`${fileName(board.titre)}.png`, sheet.current)
      }
    },
  })
  const error = arrange.error ?? rename.error ?? remove.error ?? picture.error

  function apply(items: LayoutItem[]) {
    if (!sameLayout(items, places(board))) {
      arrange.mutate(items)
    }
  }

  function submitName(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault()
    if (name?.trim() && !rename.isPending) {
      rename.mutate(name.trim())
    }
  }

  return (
    <>
      <div className="toolbar">
        <button
          type="button"
          disabled={refreshing || board.widgets.length === 0}
          onClick={() => void client.invalidateQueries({ queryKey: ['widget', board.id] })}
        >
          {refreshing ? 'Actualisation…' : 'Actualiser'}
        </button>
        <button
          type="button"
          className="secondary"
          disabled={picture.isPending || refreshing || board.widgets.length === 0}
          onClick={() => {
            picture.mutate()
          }}
        >
          {picture.isPending ? 'Export…' : 'Exporter en PNG'}
        </button>
        {editable && (
          <button
            type="button"
            className="secondary"
            onClick={() => {
              setName(name === null ? board.titre : null)
            }}
          >
            Renommer
          </button>
        )}
        {board.a_moi && (
          <>
            <button
              type="button"
              className="secondary"
              aria-expanded={sharing}
              onClick={() => {
                setSharing(!sharing)
              }}
            >
              Partager
            </button>
            <button
              type="button"
              className="secondary"
              onClick={() => {
                if (window.confirm(`Supprimer définitivement « ${board.titre} » et ses widgets ?`)) {
                  remove.mutate()
                }
              }}
            >
              Supprimer
            </button>
          </>
        )}
      </div>
      {name !== null && (
        <form onSubmit={submitName} className="inline-form">
          <label htmlFor={inputId}>Nom du tableau</label>
          <input
            id={inputId}
            required
            maxLength={120}
            value={name}
            onChange={(event) => {
              setName(event.target.value)
            }}
          />
          <button type="submit">Enregistrer</button>
        </form>
      )}
      {sharing && <SharePanel dashboardId={board.id} canAdd={editable} />}
      {error && (
        <p role="alert" className="error">
          {error.message}
        </p>
      )}
      {cut.length > 0 && (
        <p role="status" className="note">
          L’image ne montre que la partie visible de {cut.map((title) => `« ${title} »`).join(', ')} : agrandissez ces
          widgets pour tout exporter.
        </p>
      )}
      <p role="status" className="visually-hidden">
        {board.widgets.length > 0 && (refreshing ? 'Calcul des widgets en cours…' : 'Calcul des widgets terminé.')}
      </p>
      {board.widgets.length > 0 && (
        <FilterBar
          filters={filters}
          onApply={(next) => {
            setFilters(next)
            setCut([])
          }}
        />
      )}
      <div ref={sheet} className="sheet">
        <h1 ref={heading} tabIndex={-1}>
          {board.titre}
        </h1>
        {!board.a_moi && <p className="note">Partagé en lecture par {board.proprietaire}.</p>}
        {describeFilters(filters) && <p className="note">Filtres : {describeFilters(filters)}.</p>}
        {board.widgets.length === 0 ? (
          <p>
            Ce tableau est vide.{' '}
            {editable && (
              <>
                <a href={QUESTION_HREF}>Posez une question</a>, puis épinglez la réponse ici.
              </>
            )}
          </p>
        ) : (
          <DashboardGrid items={board.widgets} editable={editable} onArrange={apply}>
            {(widget, size) => (
              <WidgetCard
                dashboardId={board.id}
                widget={widget}
                query={toQuery(filters)}
                editable={editable}
                size={size}
                onMove={(move) => {
                  apply(nudge(places(board), widget.id, move))
                }}
                onRemoved={() => {
                  heading.current?.focus()
                }}
              />
            )}
          </DashboardGrid>
        )}
      </div>
    </>
  )
}

/** Un tableau de bord, le sien ou partagé en lecture (F33 à F38). */
export function DashboardView({ id }: { id: string }) {
  const board = useQuery({ queryKey: ['dashboard', id], queryFn: () => getDashboard(id) })
  return (
    <>
      <p>
        <a href={DASHBOARDS_HREF}>← Tous les tableaux de bord</a>
      </p>
      {board.isPending && <p role="status">Chargement…</p>}
      {board.isError && <ErrorBox error={board.error} onRetry={() => void board.refetch()} />}
      {/* Gardé malgré une relecture en échec : ni les filtres ni une saisie ne se perdent. */}
      {board.data && <Board board={board.data} />}
    </>
  )
}
