import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, describe, expect, it, vi } from 'vitest'
import App from './App'

function jsonResponse(body: unknown, status = 200, contentType = 'application/json'): Response {
  return new Response(JSON.stringify(body), { status, headers: { 'Content-Type': contentType } })
}

const ANSWERED = {
  status: 'answered',
  question: 'Combien ?',
  interpretation: "Nombre d'enseignants-chercheurs permanents de Polytech Marseille en 2026.",
  sql: 'SELECT 1',
  assumptions: [],
  confidence: null,
  result: { columns: [{ name: 'n', type: 'integer', unit: null }], rows: [[124]], row_count: 1, truncated: false },
  chart_suggestion: null,
  sources: [{ document_id: 26, title: 'Fiche CTI', page: 5 }],
  warnings: [],
  clarification: null,
  abstention: null,
  meta: {},
}

function mockApi(questionResponse: Response) {
  return vi.spyOn(globalThis, 'fetch').mockImplementation((input) => {
    const url = typeof input === 'string' ? input : input instanceof URL ? input.href : input.url
    if (url.endsWith('/api/health')) {
      return Promise.resolve(jsonResponse({ status: 'ok', version: '0.1.0', contract: '1.0.0' }))
    }
    return Promise.resolve(questionResponse)
  })
}

function renderApp() {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  render(
    <QueryClientProvider client={client}>
      <App />
    </QueryClientProvider>,
  )
}

describe('page Question (squelette)', () => {
  afterEach(() => {
    vi.restoreAllMocks()
  })

  it("affiche l'état de l'API", async () => {
    mockApi(jsonResponse(ANSWERED))
    renderApp()
    expect(await screen.findByText(/API disponible \(contrat 1\.0\.0\)/)).toBeInTheDocument()
  })

  it('affiche ce que le moteur a compris', async () => {
    const fetchMock = mockApi(jsonResponse(ANSWERED))
    renderApp()
    await userEvent.type(screen.getByLabelText('Votre question'), 'Combien ?')
    await userEvent.click(screen.getByRole('button', { name: 'Poser la question' }))
    expect(await screen.findByText(/Polytech Marseille en 2026/)).toBeInTheDocument()
    expect(screen.getByText('1 ligne de résultat')).toBeInTheDocument()
    expect(fetchMock).toHaveBeenCalledWith('/api/v1/questions', expect.objectContaining({ method: 'POST' }))
  })

  it('affiche le message des erreurs problem+json', async () => {
    const problem = {
      type: 'about:blank',
      title: 'Modèle de langage indisponible',
      status: 503,
      detail: 'Le fournisseur de modèle ne répond pas.',
      code: 'llm_unavailable',
    }
    mockApi(jsonResponse(problem, 503, 'application/problem+json'))
    renderApp()
    await userEvent.type(screen.getByLabelText('Votre question'), 'Simule une panne')
    await userEvent.click(screen.getByRole('button', { name: 'Poser la question' }))
    expect(await screen.findByRole('alert')).toHaveTextContent('Le fournisseur de modèle ne répond pas.')
  })

  it("n'envoie pas une question vide", () => {
    mockApi(jsonResponse(ANSWERED))
    renderApp()
    expect(screen.getByRole('button', { name: 'Poser la question' })).toBeDisabled()
  })
})
