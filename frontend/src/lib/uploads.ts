// Envoi de PDF l'un après l'autre (F1). La liste vit dans le cache des requêtes : elle survit à un
// changement de page et disparaît avec la session, ce qui arrête aussi les envois restants.
import type { QueryClient } from '@tanstack/react-query'
import { ApiError, importDocument, type Document, type ImportRequest } from '../api/client'

export interface Upload {
  key: number
  name: string
  file: File
  /** `refused` : fichier rejeté par l'API ; `failed` : envoi interrompu. */
  state: 'waiting' | 'sending' | 'paused' | 'queued' | 'known' | 'refused' | 'failed'
  /** Demande créée, à suivre jusqu'à la fin de l'extraction. */
  request: number | null
  /** Demande terminée : son issue n'est plus interrogée. */
  outcome: ImportRequest | null
  /** Document existant, si ce fichier était déjà importé. */
  known: Document | null
  error: string
}

/** Demande que le worker d'import n'a pas encore terminée. */
export function isOpen(request: ImportRequest | undefined): boolean {
  return request?.statut === 'en_attente' || request?.statut === 'en_cours'
}

export const UPLOADS_KEY = ['uploads']
let lastKey = 0

function read(client: QueryClient): Upload[] | undefined {
  return client.getQueryData<Upload[]>(UPLOADS_KEY)
}

function patch(client: QueryClient, key: number, change: Partial<Upload>): void {
  client.setQueryData<Upload[]>(UPLOADS_KEY, (uploads) =>
    uploads?.map((upload) => (upload.key === key ? { ...upload, ...change } : upload)),
  )
}

/** Pause demandée par l'API quand sa file est pleine (F1 : 100 demandes en attente). */
function pause(seconds: number): Promise<void> {
  return new Promise((resolve) => {
    setTimeout(resolve, seconds * 1000)
  })
}

async function sendAll(client: QueryClient): Promise<void> {
  for (;;) {
    const next = read(client)?.find((upload) => upload.state === 'waiting')
    if (!next) {
      return
    }
    patch(client, next.key, { state: 'sending', error: '' })
    try {
      const { demande, deja_importe: known } = await importDocument(next.file)
      patch(client, next.key, { state: demande ? 'queued' : 'known', request: demande?.id ?? null, known })
    } catch (error) {
      if (error instanceof ApiError && error.code === 'busy') {
        patch(client, next.key, { state: 'paused' })
        await pause(error.retryAfter ?? 5)
        patch(client, next.key, { state: 'waiting' })
      } else {
        const refused = error instanceof ApiError && error.status >= 400 && error.status < 500
        const message = error instanceof Error ? error.message : String(error)
        patch(client, next.key, { state: refused ? 'refused' : 'failed', error: message })
      }
    }
    if (!read(client)?.some((upload) => upload.key === next.key)) {
      return // session fermée entre-temps : une autre liste a pu commencer
    }
    void client.invalidateQueries({ queryKey: ['documents'] })
  }
}

function start(client: QueryClient): void {
  if (!read(client)?.some(({ state }) => state === 'sending' || state === 'paused')) {
    void sendAll(client)
  }
}

export function addUploads(client: QueryClient, files: File[]): void {
  const added = files.map((file): Upload => {
    lastKey += 1
    return { key: lastKey, name: file.name, file, state: 'waiting', request: null, outcome: null, known: null, error: '' }
  })
  client.setQueryData<Upload[]>(UPLOADS_KEY, (uploads) => [...(uploads ?? []), ...added])
  start(client)
}

export function retryUploads(client: QueryClient, keys: number[]): void {
  for (const key of keys) {
    patch(client, key, { state: 'waiting', error: '' })
  }
  start(client)
}

/** Note l'issue d'une demande, une seule fois, et relit la liste des documents. */
export function settleUpload(client: QueryClient, key: number, outcome: ImportRequest): void {
  if (read(client)?.some((upload) => upload.key === key && !upload.outcome)) {
    patch(client, key, { outcome })
    void client.invalidateQueries({ queryKey: ['documents'] })
  }
}
