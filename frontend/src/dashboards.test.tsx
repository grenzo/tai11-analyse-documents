import { screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it, vi } from 'vitest'
import type { DashboardDetail, QuestionResponse, Result, Widget, WidgetData } from './api/client'
import { filterChoices, limiter, toQuery } from './lib/dashboards'
import { fileName, toCsv } from './lib/download'
import { compact, nudge } from './lib/layout'
import { ask, EDITOR, open, problem, sent, SESSION, type Replies } from './test-app'
import answered from '../../nl2sql/src/nl2sql/fixtures/answered.json'
import series from '../../nl2sql/src/nl2sql/fixtures/answered_series.json'

vi.mock('./components/Chart', () => ({
  default: ({ description }: { description: string }) => <div role="img" aria-label={description} />,
}))

const ID = '11111111-1111-4111-8111-111111111111'
const PATH = `/api/v1/dashboards/${ID}`
const LATER = { timeout: 5000 } // premier chargement de la page, à la demande

function widget(name: string, place: Partial<Widget>): Widget {
  return {
    id: name,
    titre: `Widget ${name}`,
    question: 'Quelles écoles ?',
    sql: 'SELECT 1',
    graphique: { type: 'bar', x: 'ecole', y: 'enseignants_chercheurs', series: null },
    niveau_confiance: 'élevée',
    x: 0,
    y: 0,
    largeur: 6,
    hauteur: 6,
    ...place,
  }
}

const BOARD: DashboardDetail = {
  id: ID,
  titre: 'Recherche',
  proprietaire: 'Camille',
  a_moi: true,
  nb_widgets: 2,
  modifie_le: '2026-12-18T16:00:00Z',
  widgets: [widget('a', {}), widget('b', { y: 6 })],
}
const DATA: WidgetData = {
  result: (series as QuestionResponse).result as Result,
  chart_suggestion: null,
  sources: (series as QuestionResponse).sources,
  warnings: [],
  filters_applied: [],
  filters_ignored: [],
}
const DOCUMENTS = {
  documents: [
    { ecole: 'NICE', campagne: 2026, actif: true },
    { ecole: 'LILLE', campagne: 2025, actif: true },
    { ecole: 'RETIREE', campagne: 2024, actif: false },
  ],
  demandes: [],
}

function show(replies: Replies = {}, board: Partial<DashboardDetail> = {}, session: object = EDITOR) {
  window.location.hash = `#/tableaux/${ID}`
  return open({
    'GET /api/v1/auth/me': { body: session },
    'GET /api/v1/documents?limit=1000': { body: DOCUMENTS },
    [`GET ${PATH}`]: { body: { ...BOARD, ...board } },
    [`GET ${PATH}/widgets/a/data`]: { body: DATA },
    [`GET ${PATH}/widgets/b/data`]: { body: DATA },
    ...replies,
  })
}

async function choose(name: string, action: string) {
  const card = await screen.findByRole('article', { name }, LATER)
  await userEvent.click(within(card).getByRole('button', { name: `Actions : ${name}` }))
  await userEvent.click(within(card).getByRole('button', { name: action }))
  return card
}

describe('épingler', () => {
  it('crée un tableau et y met la réponse avec le graphique choisi', async () => {
    await ask({ body: series }, {}, {
      'GET /api/v1/auth/me': { body: EDITOR },
      'GET /api/v1/dashboards': { body: [] },
      'POST /api/v1/dashboards': { status: 201, body: { ...BOARD, widgets: [] } },
      [`POST ${PATH}/widgets`]: { status: 201, body: widget('a', {}) },
    })
    await userEvent.selectOptions(await screen.findByLabelText('Affichage'), 'Secteurs')
    await userEvent.click(screen.getByRole('button', { name: 'Épingler' }))
    await userEvent.type(await screen.findByLabelText('Nom du nouveau tableau'), 'Recherche')
    await userEvent.click(screen.getByRole('button', { name: 'Épingler la réponse' }))
    expect(await screen.findByRole('link', { name: 'Recherche' })).toHaveAttribute('href', `#/tableaux/${ID}`)
    expect(sent.find((call) => call.path === `${PATH}/widgets`)).toMatchObject({
      csrf: 'jeton',
      body: {
        request_id: (series as QuestionResponse).meta.request_id,
        graphique: { type: 'pie', x: 'ecole', y: 'enseignants_chercheurs' },
      },
    })
  })

  it("ne crée pas un deuxième tableau quand l'épinglage échoue", async () => {
    let created = false
    let tries = 0
    await ask({ body: answered }, {}, {
      'GET /api/v1/auth/me': { body: EDITOR },
      'GET /api/v1/dashboards': () => ({ body: created ? [BOARD] : [] }),
      'POST /api/v1/dashboards': () => {
        created = true
        return { status: 201, body: { ...BOARD, widgets: [] } }
      },
      [`POST ${PATH}/widgets`]: () =>
        ++tries === 1 ? problem(503, 'database_unavailable', 'Panne', 'Base arrêtée.') : { status: 201, body: widget('a', {}) },
    })
    await userEvent.click(await screen.findByRole('button', { name: 'Épingler' }))
    await userEvent.type(await screen.findByLabelText('Nom du nouveau tableau'), 'Recherche')
    await userEvent.click(screen.getByRole('button', { name: 'Épingler la réponse' }))
    expect(await screen.findByRole('alert')).toHaveTextContent('Base arrêtée.')
    await userEvent.click(screen.getByRole('button', { name: 'Épingler la réponse' }))
    expect(await screen.findByText(/Réponse épinglée dans/)).toBeInTheDocument()
    expect(sent.filter((call) => call.method === 'POST' && call.path === '/api/v1/dashboards')).toHaveLength(1)
  })

  it("n'est pas proposé à un lecteur", async () => {
    await ask({ body: answered })
    expect(await screen.findByText('Voir la requête SQL')).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Épingler' })).not.toBeInTheDocument()
  })
})

describe('tableau de bord', () => {
  it('sépare ses tableaux de ceux partagés', async () => {
    window.location.hash = '#/tableaux'
    open({
      'GET /api/v1/auth/me': { body: EDITOR },
      'GET /api/v1/dashboards': { body: [BOARD, { ...BOARD, id: 'x', titre: 'Insertion', a_moi: false, proprietaire: 'Sacha' }] },
    })
    const mine = await screen.findByRole('region', { name: 'Mes tableaux' }, LATER)
    expect(within(mine).getByRole('link', { name: 'Recherche' })).toHaveAttribute('href', `#/tableaux/${ID}`)
    expect(screen.getByRole('region', { name: 'Partagés avec moi' })).toHaveTextContent('partagé par Sacha')
  })

  it('laisse un propriétaire redevenu lecteur retrouver ses tableaux', async () => {
    window.location.hash = '#/tableaux'
    open({ 'GET /api/v1/dashboards': { body: [BOARD] } })
    expect(await screen.findByRole('link', { name: 'Recherche' }, LATER)).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Créer' })).not.toBeInTheDocument()
  })

  it('affiche les widgets, leurs réserves et leurs données', async () => {
    show({
      [`GET ${PATH}/widgets/b/data`]: {
        body: { ...DATA, warnings: [{ code: 'filter_ignored', message: 'Filtre sans effet ici.' }] },
      },
    })
    await waitFor(() => {
      expect(screen.getAllByRole('img', { name: /^Barres/ })).toHaveLength(2)
    }, LATER)
    expect(screen.getByText('Filtre sans effet ici.')).toBeInTheDocument()
    expect(screen.getByRole('heading', { level: 1, name: 'Recherche' })).toBeInTheDocument()
    expect(screen.getAllByText('Polytech Sorbonne')).toHaveLength(2)
  })

  it('rejoue tous les widgets avec les filtres choisis', async () => {
    const query = 'ecole=NICE&campagne=2026&reseau_polytech=true'
    show({
      [`GET ${PATH}/widgets/a/data?${query}`]: { body: DATA },
      [`GET ${PATH}/widgets/b/data?${query}`]: problem(409, 'replay_failed', 'Widget à refaire', 'Reposez la question.'),
    })
    await userEvent.click(await screen.findByText('Filtres', {}, LATER))
    expect(screen.queryByLabelText('RETIREE')).not.toBeInTheDocument()
    await userEvent.click(await screen.findByLabelText('NICE'))
    await userEvent.click(screen.getByLabelText('2026'))
    await userEvent.click(screen.getByLabelText('Réseau Polytech seulement'))
    await userEvent.click(screen.getByRole('button', { name: 'Appliquer' }))
    expect(await screen.findByText('Reposez la question.')).toBeInTheDocument()
    expect(screen.getByRole('article', { name: 'Widget a' })).toHaveTextContent('Polytech Sorbonne')
    expect(screen.getByRole('article', { name: 'Widget b' })).not.toHaveTextContent('Polytech Sorbonne')
  })

  it('abandonne les rejeux en attente quand la page est quittée', async () => {
    const widgets = ['a', 'b', 'c', 'd', 'e', 'f'].map((name, index) => widget(name, { y: 6 * index }))
    const never = () => new Promise<never>(() => undefined)
    const replays = () => sent.filter((call) => call.path.endsWith('/data')).length
    const view = show(
      Object.fromEntries(widgets.map(({ id }) => [`GET ${PATH}/widgets/${id}/data`, { wait: never() }])),
      { widgets },
    )
    await waitFor(() => {
      expect(replays()).toBe(4)
    }, LATER)
    view.unmount()
    await new Promise((resolve) => setTimeout(resolve, 20))
    expect(replays()).toBe(4)
  })

  it('garde le tableau et le message quand la disposition ne peut pas être enregistrée', async () => {
    let down = false
    const failure = problem(503, 'database_unavailable', 'Panne', 'Base arrêtée.')
    show({
      [`GET ${PATH}`]: () => (down ? failure : { body: BOARD }),
      [`PUT ${PATH}/layout`]: () => {
        down = true
        return failure
      },
    })
    const card = await choose('Widget b', 'Modifier')
    await userEvent.click(within(card).getByRole('button', { name: 'Monter' }))
    expect((await screen.findAllByText('Base arrêtée.')).length).toBeGreaterThan(0)
    await waitFor(() => {
      expect(sent.filter((call) => call.method === 'GET' && call.path === PATH)).toHaveLength(2)
    })
    expect(screen.getByRole('article', { name: 'Widget b' })).toBeInTheDocument()
  })

  it('montre les lignes quand elles ne tiennent plus dans un graphique', async () => {
    const rows = Array.from({ length: 41 }, (_, index) => [`École ${String(index)}`, index])
    const columns = DATA.result.columns.filter((column) => ['ecole', 'enseignants_chercheurs'].includes(column.name))
    show({ [`GET ${PATH}/widgets/a/data`]: { body: { ...DATA, result: { ...DATA.result, columns, rows, row_count: 41 } } } })
    const card = await screen.findByRole('article', { name: 'Widget a' }, LATER)
    const row = await within(card).findByText('École 0')
    expect(row.closest('details')).toBeNull()
  })

  it('rappelle une confiance faible sur le widget', async () => {
    show({}, { widgets: [widget('a', { niveau_confiance: 'faible' })] })
    expect(await screen.findByText(/Confiance faible/, {}, LATER)).toBeVisible()
  })

  it("attend et réessaie quand l'API n'a plus de place", async () => {
    let calls = 0
    show({
      [`GET ${PATH}/widgets/a/data`]: () =>
        ++calls === 1
          ? { ...problem(429, 'too_many_refreshes', 'Trop', 'Trop de rejeux.'), headers: { 'Retry-After': '0.01' } }
          : { body: DATA },
    })
    await waitFor(() => {
      expect(screen.getAllByRole('img', { name: /^Barres/ })).toHaveLength(2)
    }, LATER)
    expect(screen.queryByText('Trop de rejeux.')).not.toBeInTheDocument()
  })

  it('déplace un widget au clavier et enregistre la disposition', async () => {
    show({ [`PUT ${PATH}/layout`]: { status: 204 } })
    const card = await choose('Widget b', 'Modifier')
    await userEvent.click(within(card).getByRole('button', { name: 'Monter' }))
    await waitFor(() => {
      expect(sent.find((call) => call.method === 'PUT')).toMatchObject({
        body: [
          { id: 'a', x: 0, y: 6, largeur: 6, hauteur: 6 },
          { id: 'b', x: 0, y: 0, largeur: 6, hauteur: 6 },
        ],
      })
    })
  })

  it('garde le focus dans le widget au clavier', async () => {
    show()
    const card = await choose('Widget a', 'Modifier')
    const actions = within(card).getByRole('button', { name: 'Actions : Widget a' })
    expect(within(card).getByLabelText('Titre')).toHaveFocus()
    await userEvent.click(within(card).getByRole('button', { name: 'Annuler' }))
    expect(actions).toHaveFocus()
    await userEvent.keyboard('{Enter}{Tab}{Escape}')
    expect(actions).toHaveFocus()
    expect(within(card).queryByRole('button', { name: 'Modifier' })).not.toBeInTheDocument()
  })

  it('change le titre et le graphique, puis retire un widget', async () => {
    show({
      [`PATCH ${PATH}/widgets/a`]: {
        body: widget('a', { titre: 'Permanents', graphique: { type: 'table', x: null, y: null, series: null } }),
      },
      [`DELETE ${PATH}/widgets/a`]: { status: 204 },
      'GET /api/v1/dashboards': { body: [] },
    })
    const card = await choose('Widget a', 'Modifier')
    await userEvent.clear(within(card).getByLabelText('Titre'))
    await userEvent.type(within(card).getByLabelText('Titre'), 'Permanents')
    await userEvent.selectOptions(await within(card).findByLabelText('Affichage'), 'Tableau seul')
    await userEvent.click(within(card).getByRole('button', { name: 'Enregistrer' }))
    expect(await screen.findByRole('article', { name: 'Permanents' })).toBeInTheDocument()
    expect(sent.at(-1)?.body).toMatchObject({ titre: 'Permanents', graphique: { type: 'table' } })
    vi.spyOn(window, 'confirm').mockReturnValue(true)
    await choose('Permanents', 'Retirer')
    await waitFor(() => {
      expect(screen.queryByRole('article', { name: 'Permanents' })).not.toBeInTheDocument()
    })
  })

  it('partage en lecture et retire un partage', async () => {
    const share = { utilisateur_id: 7, email: 'sacha@exemple.fr', nom: 'Sacha' }
    let shares: object[] = []
    show({
      [`GET ${PATH}/shares`]: () => ({ body: shares }),
      [`POST ${PATH}/shares`]: () => {
        shares = [share]
        return { status: 201, body: share }
      },
      [`DELETE ${PATH}/shares/7`]: () => {
        shares = []
        return { status: 204 }
      },
    })
    await userEvent.click(await screen.findByRole('button', { name: 'Partager' }, LATER))
    const panel = screen.getByRole('region', { name: 'Partage' })
    await userEvent.type(within(panel).getByLabelText('Adresse du compte'), 'sacha@exemple.fr')
    await userEvent.click(within(panel).getByRole('button', { name: 'Partager' }))
    await userEvent.click(await within(panel).findByRole('button', { name: 'Ne plus partager avec sacha@exemple.fr' }))
    expect(await within(panel).findByText(/partagé avec personne/)).toBeInTheDocument()
  })

  it('laisse un destinataire lire, sans rien modifier', async () => {
    show({}, { a_moi: false }, SESSION)
    const card = await screen.findByRole('article', { name: 'Widget a' }, LATER)
    await userEvent.click(within(card).getByRole('button', { name: /^Actions/ }))
    expect(within(card).getByRole('button', { name: 'Exporter en CSV' })).toBeInTheDocument()
    for (const name of ['Modifier', 'Retirer', 'Renommer', 'Partager', 'Supprimer']) {
      expect(screen.queryByRole('button', { name })).not.toBeInTheDocument()
    }
  })

  it('explique un accès refusé', async () => {
    show({ [`GET ${PATH}`]: problem(403, 'forbidden', 'Accès refusé', 'Ce tableau ne vous est pas partagé.') })
    expect(await screen.findByRole('alert', {}, LATER)).toHaveTextContent('Ce tableau ne vous est pas partagé.')
  })
})

describe('disposition', () => {
  const items = [
    { id: 'a', x: 0, y: 0, largeur: 6, hauteur: 4 },
    { id: 'b', x: 6, y: 0, largeur: 6, hauteur: 6 },
    { id: 'c', x: 0, y: 4, largeur: 12, hauteur: 2 },
  ]

  it('ne laisse ni trou ni chevauchement', () => {
    expect(compact(items).map((item) => item.y)).toEqual([0, 0, 6])
  })

  it('reste dans la grille et échange les widgets voisins', () => {
    expect(nudge(items, 'a', 'left').find((item) => item.id === 'a')).toMatchObject({ x: 0 })
    expect(nudge(items, 'b', 'wider').find((item) => item.id === 'b')).toMatchObject({ x: 5, largeur: 7, y: 4 })
    expect(nudge(compact(items), 'a', 'down').map((item) => item.y)).toEqual([2, 2, 0])
    expect(nudge(items, 'a', 'up')).toEqual(items)
  })

  it('monte aussi sous des colonnes de hauteurs différentes', () => {
    const uneven = [
      { id: 'a', x: 0, y: 0, largeur: 6, hauteur: 12 },
      { id: 'k1', x: 6, y: 0, largeur: 3, hauteur: 3 },
      { id: 'k2', x: 6, y: 3, largeur: 3, hauteur: 3 },
      { id: 'c', x: 0, y: 12, largeur: 12, hauteur: 6 },
    ]
    const at = (id: string, move: 'up' | 'down') => nudge(uneven, id, move).find((item) => item.id === id)?.y
    expect(at('c', 'up')).toBe(0)
    expect(at('a', 'down')).toBeGreaterThan(0)
    expect(at('k2', 'down')).toBeGreaterThan(3)
  })
})

describe('export et filtres', () => {
  it('écrit un CSV pour un tableur français, sans formule active', () => {
    const csv = toCsv({
      columns: [
        { name: 'nom_ecole', type: 'text', unit: null },
        { name: 'taux_reussite_pct', type: 'number', unit: '%' },
      ],
      rows: [['=HYPERLINK("x")', 91.5], ['Nice ; Sophia', null]],
      row_count: 2,
      truncated: false,
    })
    expect(csv).toBe('\uFEFFNom école;Taux réussite (%)\r\n"\'=HYPERLINK(""x"")";91,5\r\n"Nice ; Sophia";\r\n')
    const cells = (text: string) =>
      toCsv({ columns: [{ name: 'ecole', type: 'text', unit: null }], rows: [[text]], row_count: 1, truncated: false })
        .split('\r\n')[1]
    expect(cells('Nice,=1+1')).toBe('"Nice,=1+1"')
    expect(cells('  =1+1')).toBe("'  =1+1")
    expect(fileName('Réussite : où en est-on ?')).toBe('reussite-ou-en-est-on')
  })

  it('ne propose que les fiches actives', () => {
    const documents = DOCUMENTS.documents as Parameters<typeof filterChoices>[0]
    expect(filterChoices(documents)).toEqual({ ecoles: ['LILLE', 'NICE'], campagnes: [2026, 2025] })
    expect(toQuery({ ecoles: ['NICE', 'LILLE'], campagnes: [], sources: ['cti'], reseau: false })).toBe(
      'ecole=NICE&ecole=LILLE&source=cti',
    )
  })

  it('oublie une tâche abandonnée avant son tour', async () => {
    const run = limiter(1)
    const stop = new AbortController()
    const done: string[] = []
    let release: (value: null) => void = () => undefined
    const gate = new Promise<null>((resolve) => {
      release = resolve
    })
    const first = run(() => gate)
    void run(() => Promise.resolve(done.push('abandonnée')), stop.signal)
    const last = run(() => Promise.resolve(done.push('dernière')))
    stop.abort()
    release(null)
    await Promise.all([first, last])
    expect(done).toEqual(['dernière'])
  })

  it('borne les rejeux simultanés, même après un échec', async () => {
    const run = limiter(2)
    let now = 0
    let most = 0
    const task = (fail: boolean) => async () => {
      most = Math.max(most, ++now)
      await Promise.resolve()
      now -= 1
      if (fail) {
        throw new Error('échec')
      }
    }
    await Promise.allSettled([true, false, true, false, false].map((fail) => run(task(fail))))
    await run(task(false))
    expect(most).toBe(2)
  })
})
