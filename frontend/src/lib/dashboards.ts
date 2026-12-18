// Filtres globaux (F36) et rejeu des widgets, dans les limites de l'API (ADR 0008).
import { ApiError, type Document } from '../api/client'

export type SourceCode = 'cti' | 'defi'
export interface Filters {
  ecoles: string[]
  campagnes: number[]
  sources: SourceCode[]
  reseau: boolean
}

/** Bornes de l'API pour un filtre. */
export const MAX_SCHOOLS = 50
export const MAX_CAMPAIGNS = 20

export const NO_FILTERS: Filters = { ecoles: [], campagnes: [], sources: [], reseau: false }
export const SOURCES: Record<SourceCode, string> = { cti: 'CTI', defi: 'DEFI' }

export function toQuery(filters: Filters): string {
  const query = new URLSearchParams()
  filters.ecoles.forEach((ecole) => {
    query.append('ecole', ecole)
  })
  filters.campagnes.forEach((campagne) => {
    query.append('campagne', String(campagne))
  })
  filters.sources.forEach((source) => {
    query.append('source', source)
  })
  if (filters.reseau) {
    query.append('reseau_polytech', 'true')
  }
  return query.toString()
}

export function describeFilters(filters: Filters): string {
  return [
    filters.reseau ? 'réseau Polytech' : '',
    filters.ecoles.length > 0 ? `écoles ${filters.ecoles.join(', ')}` : '',
    filters.campagnes.length > 0 ? `campagnes ${filters.campagnes.join(', ')}` : '',
    filters.sources.length > 0 ? `sources ${filters.sources.map((source) => SOURCES[source]).join(', ')}` : '',
  ]
    .filter(Boolean)
    .join(' ; ')
}

/** Écoles et campagnes des fiches qui servent aux réponses. */
export function filterChoices(documents: Document[]): { ecoles: string[]; campagnes: number[] } {
  const active = documents.filter((document) => document.actif)
  const ecoles = new Set(active.map((document) => document.ecole).filter((ecole) => ecole !== null))
  const campagnes = new Set(active.map((document) => document.campagne).filter((campagne) => campagne !== null))
  return { ecoles: [...ecoles].sort((a, b) => a.localeCompare(b, 'fr')), campagnes: [...campagnes].sort((a, b) => b - a) }
}

/** Au plus `max` tâches à la fois ; une tâche abandonnée quitte la file sans avoir commencé. */
export function limiter(max: number): <T>(task: () => Promise<T>, signal?: AbortSignal) => Promise<T> {
  let running = 0
  const waiting: (() => void)[] = []
  return async (task, signal) => {
    if (running < max) {
      running += 1
    } else {
      await new Promise<void>((resolve) => {
        const start = () => {
          signal?.removeEventListener('abort', leave)
          resolve()
        }
        // Sans promesse rejetée : l'appelant a déjà cessé d'attendre ce résultat.
        const leave = () => {
          waiting.splice(waiting.indexOf(start), 1)
        }
        waiting.push(start)
        signal?.addEventListener('abort', leave, { once: true })
      })
    }
    try {
      return await task()
    } finally {
      const next = waiting.shift()
      if (next) {
        next() // la place passe directement au suivant
      } else {
        running -= 1
      }
    }
  }
}

/** L'API accepte 4 rejeux à la fois par compte. */
export const replaySlot = limiter(4)

/** Places prises (autre onglet, autres comptes) : l'API demande d'attendre quelques secondes. */
export function retryReplay(count: number, error: Error): boolean {
  return error instanceof ApiError && error.retryAfter !== null && error.retryAfter <= 10 && count < 6
}

export function replayDelay(count: number, error: Error): number {
  const wait = error instanceof ApiError ? (error.retryAfter ?? 1) : 1
  return wait * 1000 * (1 + count / 2)
}
