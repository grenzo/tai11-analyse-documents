// Client de l'API, typé à partir de l'instantané OpenAPI (npm run api:types).
import type { components, paths } from './schema'

type Schemas = components['schemas']
export type QuestionRequest = Schemas['QuestionRequest']
export type QuestionResponse = Schemas['QuestionResponse']
export type Result = Schemas['Result']
export type Column = Schemas['Column']
export type ChartSuggestion = Schemas['ChartSuggestion']
export type Confidence = Schemas['Confidence']
export type Source = Schemas['Source']
export type Session = Schemas['SessionOut']
export type Problem = Schemas['Problem']
export type Health = paths['/api/health']['get']['responses'][200]['content']['application/json']

/** Erreur d'appel à l'API, avec un message prêt à afficher (F32). */
export class ApiError extends Error {
  readonly status: number
  readonly code: string
  readonly title: string
  /** Attente demandée par l'API (en-tête Retry-After), en secondes. */
  readonly retryAfter: number | null

  constructor(status: number, code: string, title: string, message: string, retryAfter: number | null = null) {
    super(message)
    this.name = 'ApiError'
    this.status = status
    this.code = code
    this.title = title
    this.retryAfter = retryAfter
  }
}

const NETWORK_MESSAGE =
  'Le serveur ne répond pas. Vérifiez votre connexion ou réessayez dans un instant.'

function isProblem(value: unknown): value is Problem {
  return typeof value === 'object' && value !== null && 'code' in value && 'detail' in value
}

// Session et jeton CSRF (ADR 0007) : gardés en mémoire, jamais dans le stockage du navigateur.
let current: Session | null = null
let onSessionLost: (() => void) | null = null

export function rememberSession(session: Session | null): void {
  current = session
}

/** Appelé quand l'API répond que la session n'existe plus (expirée, fermée ailleurs). */
export function setSessionLostHandler(handler: (() => void) | null): void {
  onSessionLost = handler
}

/** Reprend le jeton d'une session rouverte dans un autre onglet, si c'est toujours le même compte. */
async function renewSession(): Promise<boolean> {
  const before = current
  const found = before && (await getSession())
  if (!found) {
    return false
  }
  if (found.user.id !== before.user.id) {
    onSessionLost?.()
    return false
  }
  current = found
  return true
}

async function send(path: string, init: RequestInit = {}, replay = true): Promise<Response> {
  const headers = new Headers(init.headers)
  if (init.body != null && !headers.has('Content-Type')) {
    headers.set('Content-Type', 'application/json')
  }
  if (current && init.method && init.method !== 'GET') {
    headers.set('X-CSRF-Token', current.csrf_token)
  }
  let response: Response
  try {
    response = await fetch(path, { ...init, headers })
  } catch {
    throw new ApiError(0, 'network_error', 'Connexion impossible', NETWORK_MESSAGE)
  }
  if (response.ok) {
    return response
  }
  const body: unknown = await response.json().catch(() => null)
  if (!isProblem(body)) {
    const message = `Erreur inattendue du serveur (${String(response.status)}).`
    throw new ApiError(response.status, 'http_error', 'Erreur du serveur', message)
  }
  // Refusée avant tout traitement : la rejouer une fois ne pose pas la question deux fois.
  if (body.code === 'csrf_failed' && replay && (await renewSession())) {
    return send(path, init, false)
  }
  if (body.code === 'authentication_required') {
    onSessionLost?.()
  }
  const wait = Number(response.headers.get('Retry-After') ?? 0)
  throw new ApiError(response.status, body.code, body.title, body.detail, wait > 0 ? wait : null)
}

async function getJson<T>(path: string): Promise<T> {
  return (await (await send(path)).json()) as T
}

async function postJson<T>(path: string, body: unknown): Promise<T> {
  return (await (await send(path, { method: 'POST', body: JSON.stringify(body) })).json()) as T
}

export function getHealth(): Promise<Health> {
  return getJson<Health>('/api/health')
}

/** Session en cours, ou null si personne n'est connecté. */
export async function getSession(): Promise<Session | null> {
  try {
    return await getJson<Session>('/api/v1/auth/me')
  } catch (error) {
    if (error instanceof ApiError && error.status === 401) {
      return null
    }
    throw error
  }
}

export function login(body: Schemas['LoginRequest']): Promise<Session> {
  return postJson<Session>('/api/v1/auth/login', body)
}

export async function logout(): Promise<void> {
  await send('/api/v1/auth/logout', { method: 'POST' })
}

export function askQuestion(body: QuestionRequest): Promise<QuestionResponse> {
  return postJson<QuestionResponse>('/api/v1/questions', body)
}

export async function sendFeedback(
  requestId: string,
  body: { note: -1 | 1; commentaire: string },
): Promise<void> {
  await send(`/api/v1/questions/${encodeURIComponent(requestId)}/feedback`, {
    method: 'POST',
    body: JSON.stringify(body),
  })
}

/** Adresse du PDF source, ouvert à la page citée (F28). */
export function pdfUrl(documentId: number, page: number): string {
  return `/api/v1/documents/${String(documentId)}/pdf#page=${String(page)}`
}
