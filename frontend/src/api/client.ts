// Client de l'API, typé à partir de l'instantané OpenAPI (npm run api:types).
import type { components, paths } from './schema'

export type QuestionRequest = components['schemas']['QuestionRequest']
export type QuestionResponse = components['schemas']['QuestionResponse']
export type Problem = components['schemas']['Problem']
export type Health = paths['/api/health']['get']['responses'][200]['content']['application/json']

/** Erreur d'appel à l'API, avec un message prêt à afficher (F32). */
export class ApiError extends Error {
  readonly status: number
  readonly code: string

  constructor(status: number, code: string, message: string) {
    super(message)
    this.name = 'ApiError'
    this.status = status
    this.code = code
  }
}

const NETWORK_MESSAGE =
  'Le serveur ne répond pas. Vérifiez votre connexion ou réessayez dans un instant.'

function isProblem(value: unknown): value is Problem {
  return typeof value === 'object' && value !== null && 'code' in value && 'detail' in value
}

async function request<T>(path: string, init: RequestInit = {}): Promise<T> {
  let response: Response
  try {
    response = await fetch(path, { ...init, headers: { 'Content-Type': 'application/json' } })
  } catch {
    throw new ApiError(0, 'network_error', NETWORK_MESSAGE)
  }
  if (!response.ok) {
    const body: unknown = await response.json().catch(() => null)
    if (isProblem(body)) {
      throw new ApiError(response.status, body.code, body.detail)
    }
    throw new ApiError(response.status, 'http_error', `Erreur inattendue du serveur (${String(response.status)}).`)
  }
  return (await response.json()) as T
}

export function getHealth(): Promise<Health> {
  return request<Health>('/api/health')
}

export function askQuestion(body: QuestionRequest): Promise<QuestionResponse> {
  return request<QuestionResponse>('/api/v1/questions', { method: 'POST', body: JSON.stringify(body) })
}
