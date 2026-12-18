// Application entière sur une API simulée, pour les tests de pages.
import { onlineManager, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, vi } from 'vitest'
import App from './App'
import { createQueryClient } from './queryClient'
import { clearDraft } from './session'

export const SESSION = {
  user: { id: 1, email: 'lecteur@exemple.fr', nom: 'Camille', role: 'lecteur', actif: true },
  csrf_token: 'jeton',
  expires_at: '2026-12-18T20:00:00Z',
}
export const EDITOR = { ...SESSION, user: { ...SESSION.user, role: 'editeur' } }

export interface Reply {
  status?: number
  body?: unknown
  headers?: Record<string, string>
  /** Réponse retenue jusqu'à la fin de cette promesse. */
  wait?: Promise<unknown>
}
export type Replies = Record<string, Reply | (() => Reply)>

interface Sent {
  path: string
  method: string
  body: unknown
  csrf: string | null
  type: string | null
}

/** Appels reçus par l'API simulée pendant le test. */
export const sent: Sent[] = []

export function problem(status: number, code: string, title: string, detail: string): Reply {
  return { status, body: { type: 'about:blank', title, status, detail, code } }
}

export function open(replies: Replies, { accounts = 'on' } = {}) {
  const all: Replies = {
    'GET /api/health': { body: { status: 'ok', version: '0.1.0', contract: '1.0.0', accounts } },
    'GET /api/v1/auth/me': { body: SESSION },
    ...replies,
  }
  vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
    const path = typeof input === 'string' ? input : input instanceof URL ? input.pathname : input.url
    const method = init?.method ?? 'GET'
    const body: unknown = typeof init?.body === 'string' ? JSON.parse(init.body) : null
    const headers = new Headers(init?.headers)
    sent.push({ path, method, body, csrf: headers.get('X-CSRF-Token'), type: headers.get('Content-Type') })
    const found = all[`${method} ${path}`]
    if (!found) {
      return Promise.reject(new TypeError(`appel imprévu : ${method} ${path}`))
    }
    const reply = typeof found === 'function' ? found() : found
    const status = reply.status ?? 200
    const aborted = new Promise<never>((_, reject) => {
      init?.signal?.addEventListener('abort', () => {
        reject(new DOMException('Abandon', 'AbortError'))
      })
    })
    return Promise.race([reply.wait ?? Promise.resolve(), aborted]).then(
      () => new Response(status === 204 ? null : JSON.stringify(reply.body), { status, headers: reply.headers ?? {} }),
    )
  })
  return render(
    <QueryClientProvider client={createQueryClient(0)}>
      <App />
    </QueryClientProvider>,
  )
}

export async function ask(reply: Reply | (() => Reply), options = {}, others: Replies = {}) {
  const view = open({ 'POST /api/v1/questions': reply, ...others }, options)
  await userEvent.type(await screen.findByLabelText('Votre question'), 'Combien ?')
  await userEvent.click(screen.getByRole('button', { name: 'Poser la question' }))
  return view
}

class StillObserver {
  observe() {
    return undefined
  }
  unobserve() {
    return undefined
  }
  disconnect() {
    return undefined
  }
}

beforeEach(() => {
  sent.length = 0
  vi.stubGlobal('ResizeObserver', StillObserver)
  vi.stubGlobal('matchMedia', () => ({
    matches: false,
    addEventListener: () => undefined,
    removeEventListener: () => undefined,
  }))
})

afterEach(() => {
  window.location.hash = ''
  clearDraft()
  onlineManager.setOnline(true)
  vi.restoreAllMocks()
  vi.unstubAllGlobals()
})
