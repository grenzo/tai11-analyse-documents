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
export type ResponseWarning = Schemas['ResponseWarning']
export type Document = Schemas['DocumentOut']
export type Documents = Schemas['DocumentsOut']
export type ImportRequest = Schemas['ImportRequestOut']
export type Issue = Schemas['IssueOut']
export type Statistics = Schemas['StatisticsOut']
export type FeedbackItem = Schemas['FeedbackOut']
export type Example = Schemas['ExampleOut']
export type User = Schemas['UserOut']
export type Role = User['role']
export type Dashboard = Schemas['DashboardOut']
export type DashboardDetail = Schemas['DashboardDetail']
export type Widget = Schemas['WidgetOut']
export type WidgetData = Schemas['Replay']
export type LayoutItem = Schemas['LayoutItem']
export type Share = Schemas['ShareOut']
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

/**
 * Relit la session : reprend son jeton si un autre onglet l'a rouverte avec le même compte, et
 * ferme la page si le compte a changé (poste partagé).
 */
export async function renewSession(): Promise<boolean> {
  const before = current
  const found = before && (await getSession())
  if (!found || current !== before) {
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
  const sender = current?.user.id
  // Une réponse tardive d'un compte déjà parti ne concerne pas le suivant.
  const sameAccount = () => current?.user.id === sender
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
  } catch (error) {
    if (init.signal?.aborted) {
      throw error // abandon voulu, pas une panne
    }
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
  if (body.code === 'csrf_failed' && replay && sameAccount() && (await renewSession()) && sameAccount()) {
    return send(path, init, false)
  }
  if (body.code === 'authentication_required' && sameAccount()) {
    onSessionLost?.()
  }
  const wait = Number(response.headers.get('Retry-After') ?? 0)
  throw new ApiError(response.status, body.code, body.title, body.detail, wait > 0 ? wait : null)
}

async function getJson<T>(path: string, signal: AbortSignal | null = null): Promise<T> {
  return (await (await send(path, { signal })).json()) as T
}

async function sendJson<T>(method: 'POST' | 'PATCH', path: string, body: unknown): Promise<T> {
  return (await (await send(path, { method, body: JSON.stringify(body) })).json()) as T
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
  return sendJson<Session>('POST', '/api/v1/auth/login', body)
}

export async function logout(): Promise<void> {
  await send('/api/v1/auth/logout', { method: 'POST' })
}

export function askQuestion(body: QuestionRequest): Promise<QuestionResponse> {
  return sendJson<QuestionResponse>('POST', '/api/v1/questions', body)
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

// --- Documents (ADR 0009) ------------------------------------------------------------------

export function listDocuments(): Promise<Documents> {
  return getJson('/api/v1/documents?limit=1000')
}

/** Dépose un PDF, corps brut ; l'extraction se fait ensuite, sans attendre (F1). */
export async function importDocument(file: File): Promise<Schemas['ImportOut']> {
  const response = await send(`/api/v1/documents?nom=${encodeURIComponent(file.name)}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/pdf' },
    body: file,
  })
  return (await response.json()) as Schemas['ImportOut']
}

export function getImportRequest(id: number): Promise<ImportRequest> {
  return getJson(`/api/v1/documents/requests/${String(id)}`)
}

export function listIssues(id: number): Promise<Issue[]> {
  return getJson(`/api/v1/documents/${String(id)}/issues?limit=1000`)
}

export async function activateDocument(id: number): Promise<void> {
  await send(`/api/v1/documents/${String(id)}/activation`, { method: 'POST' })
}

// --- Administration (ADR 0007 et 0010) -----------------------------------------------------

const ADMIN = '/api/v1/admin'

export function getStatistics(days: number): Promise<Statistics> {
  return getJson(`${ADMIN}/stats?days=${String(days)}`)
}

export function listFeedback(note: '-1' | '1'): Promise<FeedbackItem[]> {
  return getJson(`${ADMIN}/feedback?note=${note}&limit=200`)
}

export async function markHandled(requestId: string): Promise<void> {
  await send(`${ADMIN}/feedback/${encodeURIComponent(requestId)}/handled`, { method: 'POST' })
}

export function listExamples(): Promise<Example[]> {
  return getJson(`${ADMIN}/examples`)
}

export function createExample(body: Schemas['ExampleCreate']): Promise<Example> {
  return sendJson('POST', `${ADMIN}/examples`, body)
}

export function updateExample(id: number, body: Schemas['ExampleUpdate']): Promise<Example> {
  return sendJson('PATCH', `${ADMIN}/examples/${String(id)}`, body)
}

export async function deleteExample(id: number): Promise<void> {
  await send(`${ADMIN}/examples/${String(id)}`, { method: 'DELETE' })
}

export function listUsers(): Promise<User[]> {
  return getJson(`${ADMIN}/users`)
}

export function createUser(body: Schemas['UserCreate']): Promise<User> {
  return sendJson('POST', `${ADMIN}/users`, body)
}

export function updateUser(id: number, body: Schemas['UserUpdate']): Promise<User> {
  return sendJson('PATCH', `${ADMIN}/users/${String(id)}`, body)
}

// --- Tableaux de bord (ADR 0008) ---------------------------------------------------------

const DASHBOARDS = '/api/v1/dashboards'

function dashboardPath(id: string, rest = ''): string {
  return `${DASHBOARDS}/${encodeURIComponent(id)}${rest}`
}

function widgetPath(dashboard: string, widget: string, rest = ''): string {
  return dashboardPath(dashboard, `/widgets/${encodeURIComponent(widget)}${rest}`)
}

export function listDashboards(): Promise<Dashboard[]> {
  return getJson(DASHBOARDS)
}

export function getDashboard(id: string): Promise<DashboardDetail> {
  return getJson(dashboardPath(id))
}

export function createDashboard(titre: string): Promise<DashboardDetail> {
  return sendJson('POST', DASHBOARDS, { titre })
}

export function renameDashboard(id: string, titre: string): Promise<Dashboard> {
  return sendJson('PATCH', dashboardPath(id), { titre })
}

export async function deleteDashboard(id: string): Promise<void> {
  await send(dashboardPath(id), { method: 'DELETE' })
}

export async function saveLayout(id: string, items: LayoutItem[]): Promise<void> {
  await send(dashboardPath(id, '/layout'), { method: 'PUT', body: JSON.stringify(items) })
}

export function pinAnswer(id: string, body: Schemas['WidgetPin']): Promise<Widget> {
  return sendJson('POST', dashboardPath(id, '/widgets'), body)
}

export function updateWidget(dashboard: string, widget: string, body: Schemas['WidgetUpdate']): Promise<Widget> {
  return sendJson('PATCH', widgetPath(dashboard, widget), body)
}

export async function deleteWidget(dashboard: string, widget: string): Promise<void> {
  await send(widgetPath(dashboard, widget), { method: 'DELETE' })
}

/** Rejoue la requête du widget sur les données actuelles, avec les filtres donnés (F35, F36). */
export function widgetData(
  dashboard: string,
  widget: string,
  query: string,
  signal: AbortSignal,
): Promise<WidgetData> {
  return getJson(widgetPath(dashboard, widget, `/data${query ? `?${query}` : ''}`), signal)
}

export function listShares(dashboard: string): Promise<Share[]> {
  return getJson(dashboardPath(dashboard, '/shares'))
}

export function addShare(dashboard: string, email: string): Promise<Share> {
  return sendJson('POST', dashboardPath(dashboard, '/shares'), { email })
}

export async function removeShare(dashboard: string, user: number): Promise<void> {
  await send(dashboardPath(dashboard, `/shares/${String(user)}`), { method: 'DELETE' })
}
