import { onlineManager, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import type { QuestionResponse } from './api/client'
import App from './App'
import { createQueryClient } from './queryClient'
import { clearDraft } from './session'
// Réponses enregistrées du moteur simulé : l'interface est testée sur le vrai contrat.
import abstention from '../../nl2sql/src/nl2sql/fixtures/abstention.json'
import answered from '../../nl2sql/src/nl2sql/fixtures/answered.json'
import series from '../../nl2sql/src/nl2sql/fixtures/answered_series.json'
import clarification from '../../nl2sql/src/nl2sql/fixtures/clarification.json'
import empty from '../../nl2sql/src/nl2sql/fixtures/empty.json'

vi.mock('./components/Chart', () => ({
  default: ({ description }: { description: string }) => <div role="img" aria-label={description} />,
}))

const SESSION = {
  user: { id: 1, email: 'lecteur@exemple.fr', nom: 'Camille', role: 'lecteur', actif: true },
  csrf_token: 'jeton',
  expires_at: '2026-12-18T20:00:00Z',
}

interface Reply {
  status?: number
  body?: unknown
  headers?: Record<string, string>
}
type Replies = Record<string, Reply | (() => Reply)>

interface Sent {
  path: string
  method: string
  body: unknown
  csrf: string | null
}

let sent: Sent[] = []

function problem(status: number, code: string, title: string, detail: string): Reply {
  return { status, body: { type: 'about:blank', title, status, detail, code } }
}

function open(replies: Replies, { accounts = 'on' } = {}) {
  const all: Replies = {
    'GET /api/health': { body: { status: 'ok', version: '0.1.0', contract: '1.0.0', accounts } },
    'GET /api/v1/auth/me': { body: SESSION },
    ...replies,
  }
  vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
    const path = typeof input === 'string' ? input : input instanceof URL ? input.pathname : input.url
    const method = init?.method ?? 'GET'
    const body: unknown = typeof init?.body === 'string' ? JSON.parse(init.body) : null
    sent.push({ path, method, body, csrf: new Headers(init?.headers).get('X-CSRF-Token') })
    const found = all[`${method} ${path}`]
    if (!found) {
      return Promise.reject(new TypeError(`appel imprévu : ${method} ${path}`))
    }
    const reply = typeof found === 'function' ? found() : found
    const status = reply.status ?? 200
    return Promise.resolve(new Response(status === 204 ? null : JSON.stringify(reply.body), { status, headers: reply.headers ?? {} }))
  })
  const client = createQueryClient(false)
  return render(
    <QueryClientProvider client={client}>
      <App />
    </QueryClientProvider>,
  )
}

async function ask(reply: Reply | (() => Reply), options = {}, others: Replies = {}) {
  const view = open({ 'POST /api/v1/questions': reply, ...others }, options)
  await userEvent.type(await screen.findByLabelText('Votre question'), 'Combien ?')
  await userEvent.click(screen.getByRole('button', { name: 'Poser la question' }))
  return view
}

beforeEach(() => {
  sent = []
  vi.stubGlobal('matchMedia', () => ({
    matches: false,
    addEventListener: () => undefined,
    removeEventListener: () => undefined,
  }))
})

afterEach(() => {
  clearDraft()
  onlineManager.setOnline(true)
  vi.restoreAllMocks()
  vi.unstubAllGlobals()
})

describe('session', () => {
  it('demande une connexion, puis ouvre la page', async () => {
    open({
      'GET /api/v1/auth/me': problem(401, 'authentication_required', 'Connexion requise', 'Connectez-vous.'),
      'POST /api/v1/auth/login': { body: SESSION },
    })
    await userEvent.type(await screen.findByLabelText('Adresse électronique'), 'lecteur@exemple.fr')
    await userEvent.type(screen.getByLabelText('Mot de passe'), 'secret')
    await userEvent.click(screen.getByRole('button', { name: 'Se connecter' }))
    expect(await screen.findByLabelText('Votre question')).toBeInTheDocument()
    expect(screen.getByText('Camille')).toBeInTheDocument()
  })

  it('affiche un refus de connexion', async () => {
    open({
      'GET /api/v1/auth/me': problem(401, 'authentication_required', 'Connexion requise', 'Connectez-vous.'),
      'POST /api/v1/auth/login': problem(401, 'invalid_credentials', 'Refus', 'Adresse ou mot de passe incorrect.'),
    })
    await userEvent.type(await screen.findByLabelText('Adresse électronique'), 'a@exemple.fr')
    await userEvent.type(screen.getByLabelText('Mot de passe'), 'faux')
    await userEvent.click(screen.getByRole('button', { name: 'Se connecter' }))
    expect(await screen.findByRole('alert')).toHaveTextContent('Adresse ou mot de passe incorrect.')
  })

  it('revient à la connexion quand la session expire', async () => {
    await ask(problem(401, 'authentication_required', 'Connexion requise', 'Connectez-vous.'))
    expect(await screen.findByRole('heading', { name: 'Connexion' })).toBeInTheDocument()
    expect(screen.getByRole('status')).toHaveTextContent('Votre session a expiré')
  })

  it('se déconnecte avec le jeton CSRF', async () => {
    open({ 'POST /api/v1/auth/logout': { status: 204 } })
    await userEvent.click(await screen.findByRole('button', { name: 'Se déconnecter' }))
    expect(await screen.findByRole('heading', { name: 'Connexion' })).toBeInTheDocument()
    expect(screen.queryByText(/session a expiré/)).not.toBeInTheDocument()
    expect(sent.at(-1)).toMatchObject({ path: '/api/v1/auth/logout', csrf: 'jeton' })
  })

  it.each([
    ['le serveur échoue', () => problem(500, 'http_error', 'Erreur', 'Détail.')],
    ['le réseau manque', () => { throw new TypeError('réseau') }],
  ])('ne prétend pas être déconnecté quand %s', async (_, reply) => {
    open({ 'POST /api/v1/auth/logout': reply })
    await userEvent.click(await screen.findByRole('button', { name: 'Se déconnecter' }))
    expect(await screen.findByRole('alert')).toHaveTextContent('votre session est toujours ouverte')
    expect(screen.getByLabelText('Votre question')).toBeInTheDocument()
  })

  it('reprend le jeton renouvelé dans un autre onglet, et rejoue une seule fois', async () => {
    let sessions = 0
    let refusals = 0
    open({
      'GET /api/v1/auth/me': () => ({ body: { ...SESSION, csrf_token: `jeton-${String(++sessions)}` } }),
      'POST /api/v1/auth/logout': () =>
        ++refusals === 1 ? problem(403, 'csrf_failed', 'Refus', 'Jeton invalide.') : { status: 204 },
    })
    await userEvent.click(await screen.findByRole('button', { name: 'Se déconnecter' }))
    expect(await screen.findByRole('heading', { name: 'Connexion' })).toBeInTheDocument()
    expect(sent.filter((call) => call.method === 'POST').map((call) => call.csrf)).toEqual(['jeton-1', 'jeton-2'])
  })

  it('ferme la page si un autre compte est ouvert dans le navigateur', async () => {
    let sessions = 0
    await ask(problem(403, 'csrf_failed', 'Refus', 'Jeton invalide.'), {}, {
      'GET /api/v1/auth/me': () => ({ body: { ...SESSION, user: { ...SESSION.user, id: ++sessions } } }),
    })
    expect(await screen.findByRole('heading', { name: 'Connexion' })).toBeInTheDocument()
    expect(sent.filter((call) => call.path === '/api/v1/questions')).toHaveLength(1)
  })

  it.each([
    ['rend la question au même compte', 1, 'Combien ?'],
    ['ne la montre pas à un autre compte', 2, ''],
  ])('après expiration : %s', async (_, id, expected) => {
    await ask(problem(401, 'authentication_required', 'Connexion requise', 'Connectez-vous.'), {}, {
      'POST /api/v1/auth/login': { body: { ...SESSION, user: { ...SESSION.user, id } } },
    })
    await userEvent.type(await screen.findByLabelText('Adresse électronique'), 'lecteur@exemple.fr')
    await userEvent.type(screen.getByLabelText('Mot de passe'), 'secret')
    await userEvent.click(screen.getByRole('button', { name: 'Se connecter' }))
    expect(await screen.findByLabelText('Votre question')).toHaveValue(expected)
  })

  it('signale un serveur injoignable', async () => {
    open({ 'GET /api/health': () => { throw new TypeError('réseau') } })
    expect(await screen.findByRole('alert')).toHaveTextContent('Le serveur ne répond pas')
  })
})

describe('réponse', () => {
  it('montre la valeur, la confiance, les hypothèses, les sources et la requête', async () => {
    await ask({ body: answered })
    expect(await screen.findByText(/Nombre d'enseignants-chercheurs permanents/, { selector: 'p' })).toBeInTheDocument()
    expect(screen.getByText('124', { selector: '.kpi__value' })).toBeInTheDocument()
    expect(screen.getByRole('cell', { name: '2026' })).toBeInTheDocument() // une année, pas « 2 026 »
    expect(screen.getByRole('button', { name: /Confiance élevée/ })).toHaveAccessibleDescription(/5 requêtes candidates/)
    expect(screen.getByText(/rapproché de l'école MARSEILLE/)).toBeInTheDocument()
    expect(screen.getByRole('link', { name: /Polytech Marseille.*page 5/ })).toHaveAttribute(
      'href',
      '/api/v1/documents/26/pdf#page=5',
    )
    expect(screen.getByText('Voir la requête SQL').closest('details')).not.toHaveAttribute('open')
    expect(sent.at(-1)).toMatchObject({ body: { question: 'Combien ?' }, csrf: 'jeton' })
  })

  it('ouvre les raisons de la confiance au clavier', async () => {
    await ask({ body: answered })
    const badge = await screen.findByRole('button', { name: /Confiance élevée/ })
    expect(screen.queryByRole('tooltip')).not.toBeInTheDocument()
    badge.focus()
    expect(await screen.findByRole('tooltip')).toHaveTextContent('5 requêtes candidates sur 5')
    await userEvent.keyboard('{Escape}')
    expect(screen.queryByRole('tooltip')).not.toBeInTheDocument()
  })

  it('trace le graphique suggéré et laisse le changer', async () => {
    await ask({ body: series })
    expect(await screen.findByRole('img', { name: /^Barres : Enseignants chercheurs/ })).toBeInTheDocument()
    expect(screen.getByText(/Polytech Annecy-Chambéry n'a pas de fiche/)).toBeInTheDocument()
    await userEvent.selectOptions(screen.getByLabelText('Affichage'), 'Secteurs')
    expect(await screen.findByRole('img', { name: /^Secteurs/ })).toBeInTheDocument()
    await userEvent.selectOptions(screen.getByLabelText('Affichage'), 'Tableau seul')
    expect(screen.queryByRole('img')).not.toBeInTheDocument()
    expect(screen.getByRole('cell', { name: 'Polytech Sorbonne' })).toBeInTheDocument()
  })

  it('pagine un long tableau', async () => {
    const rows = Array.from({ length: 23 }, (_, index) => [`École ${String(index + 1)}`, index])
    const long = { ...series, result: { ...series.result, rows, row_count: 23 } }
    await ask({ body: long })
    const table = await screen.findByRole('table')
    expect(within(table).getAllByRole('row')).toHaveLength(11)
    await userEvent.click(screen.getByRole('button', { name: 'Suivant' }))
    await userEvent.click(screen.getByRole('button', { name: 'Suivant' }))
    expect(screen.getByText('Lignes 21 à 23 sur 23')).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Suivant' })).toBeDisabled()
  })

  it.each([
    ['abstention', abstention, 'Je ne peux pas répondre à cette question'],
    ['clarification', clarification, 'Une précision est nécessaire'],
    ['résultat vide', empty, 'Aucune donnée trouvée'],
  ])("n'affiche aucun chiffre pour : %s", async (_, body, title) => {
    await ask({ body })
    expect(await screen.findByRole('heading', { name: title })).toBeInTheDocument()
    expect(screen.queryByRole('table')).not.toBeInTheDocument()
    expect(screen.queryByRole('img')).not.toBeInTheDocument()
  })

  it('montre un texte hostile comme du texte', async () => {
    const name = '<img src=x onerror=alert(1)>'
    const { container } = await ask({ body: { ...series, result: { ...series.result, rows: [[name, 1], ['Nice', 2]] } } })
    expect(await screen.findByRole('cell', { name })).toBeInTheDocument()
    expect(container.querySelector('img')).toBeNull()
  })

  it("ne répète pas le message d'une abstention", async () => {
    await ask({ body: { ...abstention, interpretation: abstention.abstention.message } })
    expect(await screen.findAllByText(abstention.abstention.message)).toHaveLength(1)
    expect(screen.queryByText(/Ce que j’ai compris/)).not.toBeInTheDocument()
  })

  it('relance la question avec la précision choisie', async () => {
    await ask({ body: clarification })
    await userEvent.click(await screen.findByRole('button', { name: 'Salaire brut médian des diplômés' }))
    expect(sent.at(-1)?.body).toEqual({
      question: `${clarification.question} Précision : Salaire brut médian des diplômés`,
    })
  })
})

describe('retours', () => {
  const request = `/api/v1/questions/${(answered as QuestionResponse).meta.request_id}/feedback`

  it('enregistre un 👎 dès le clic, puis une correction facultative', async () => {
    await ask({ body: answered }, {}, { [`POST ${request}`]: { status: 204 } })
    await userEvent.click(await screen.findByRole('button', { name: 'Non' }))
    expect(await screen.findByText(/votre retour est enregistré/)).toBeInTheDocument()
    expect(sent.at(-1)).toMatchObject({ path: request, body: { note: -1, commentaire: '' } })
    await userEvent.type(screen.getByLabelText(/Que fallait-il répondre/), 'Plutôt 130')
    await userEvent.click(screen.getByRole('button', { name: 'Envoyer' }))
    expect(await screen.findByText(/votre correction est enregistrée/)).toHaveFocus()
    expect(sent.at(-1)).toMatchObject({ path: request, body: { note: -1, commentaire: 'Plutôt 130' } })
  })

  it("n'existe pas en mode démonstration, ni les liens vers les PDF", async () => {
    await ask({ body: answered }, { accounts: 'off' })
    expect(await screen.findByText(/Polytech Marseille — campagne 2026, page 5/)).toBeInTheDocument()
    expect(screen.queryByRole('link', { name: /page 5/ })).not.toBeInTheDocument()
    expect(screen.queryByText(/vous aide-t-elle/)).not.toBeInTheDocument()
  })
})

describe('erreurs', () => {
  it.each([
    ['quota_exceeded', 429, /Réessayez plus tard/],
    ['database_unavailable', 503, /Prévenez un administrateur/],
    ['llm_unavailable', 503, /pas de votre question/],
  ])('explique %s et propose de réessayer', async (code, status, advice) => {
    await ask(problem(status, code, 'Titre de l’erreur', 'Détail de l’erreur.'))
    const alert = await screen.findByRole('alert')
    expect(alert).toHaveTextContent('Titre de l’erreur')
    expect(alert).toHaveTextContent('Détail de l’erreur.')
    expect(alert).toHaveTextContent(advice)
    const before = sent.length
    await userEvent.click(within(alert).getByRole('button', { name: 'Réessayer' }))
    expect(sent.length).toBe(before + 1)
  })

  it("annonce l'attente demandée par la limite de questions", async () => {
    await ask({ ...problem(429, 'rate_limited', 'Limite atteinte', 'Détail.'), headers: { 'Retry-After': '2460' } })
    expect(await screen.findByRole('alert')).toHaveTextContent('Nouvel essai possible dans 41 minutes.')
  })

  it('échoue tout de suite hors ligne, sans garder la question en attente', async () => {
    onlineManager.setOnline(false)
    await ask(() => { throw new TypeError('réseau') })
    expect(await screen.findByRole('alert')).toHaveTextContent('Le serveur ne répond pas')
    expect(screen.queryByText(/Je cherche dans les fiches/)).not.toBeInTheDocument()
  })

  it("n'envoie pas une question vide", async () => {
    open({})
    expect(await screen.findByRole('button', { name: 'Poser la question' })).toBeDisabled()
  })
})
