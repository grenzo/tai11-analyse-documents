// Envoi de PDF l'un après l'autre (F1). La liste vit dans le cache des requêtes : elle survit à un
// changement de page et disparaît avec la session, ce qui arrête aussi les envois restants.
import type { QueryClient } from '@tanstack/react-query'
import { importDocument, type Document, type ImportRequest } from '../api/client'

export interface Upload {
  key: number
  name: string
  file: File
  state: 'waiting' | 'sending' | 'queued' | 'known' | 'failed'
  /** Demande créée, à suivre jusqu'à la fin de l'extraction. */
  request: number | null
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
      patch(client, next.key, { state: 'failed', error: error instanceof Error ? error.message : String(error) })
    }
    if (read(client)) {
      void client.invalidateQueries({ queryKey: ['documents'] })
    }
  }
}

function start(client: QueryClient): void {
  if (!read(client)?.some((upload) => upload.state === 'sending')) {
    void sendAll(client)
  }
}

export function addUploads(client: QueryClient, files: File[]): void {
  const added = files.map((file): Upload => {
    lastKey += 1
    return { key: lastKey, name: file.name, file, state: 'waiting', request: null, known: null, error: '' }
  })
  client.setQueryData<Upload[]>(UPLOADS_KEY, (uploads) => [...(uploads ?? []), ...added])
  start(client)
}

export function retryUpload(client: QueryClient, key: number): void {
  patch(client, key, { state: 'waiting', error: '' })
  start(client)
}
