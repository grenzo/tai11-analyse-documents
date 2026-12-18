import { skipToken, useQuery, useQueryClient } from '@tanstack/react-query'
import { useEffect, useId, useState } from 'react'
import { getImportRequest, type ImportRequest } from '../api/client'
import { plural } from '../lib/format'
import { addUploads, isOpen, retryUploads, settleUpload, UPLOADS_KEY, type Upload } from '../lib/uploads'
import { useNotice } from './Notice'

const POLL_MS = 3000
const RETRY_MS = 15_000
const OUTCOMES: Record<string, string> = {
  extrait: 'importé',
  a_decider: 'importé, décision à prendre : voir le tableau',
  doublon: 'doublon d’une fiche déjà importée',
  deja_importe: 'déjà importé',
}

function describe(upload: Upload, request: ImportRequest | null | undefined): string {
  switch (upload.state) {
    case 'waiting':
      return 'en attente d’envoi'
    case 'sending':
      return 'envoi en cours…'
    case 'paused':
      return 'file d’import pleine, l’envoi reprendra tout seul'
    case 'known':
      return upload.known && upload.known.nom_fichier !== upload.name
        ? `déjà importé sous le nom ${upload.known.nom_fichier}`
        : 'déjà importé'
    case 'refused':
      return `refusé. ${upload.error}`
    case 'failed':
      return `échec de l’envoi. ${upload.error}`
    case 'queued':
      if (request?.statut === 'en_cours') {
        return 'extraction en cours…'
      }
      if (request?.statut === 'echec') {
        return `échec de l’import. ${request.detail}`
      }
      if (request?.statut === 'terminee') {
        return OUTCOMES[request.resultat ?? ''] ?? 'terminé'
      }
      return 'envoyé, en attente d’extraction'
  }
}

function UploadLine({ upload, listed }: { upload: Upload; listed: ImportRequest | undefined }) {
  const client = useQueryClient()
  const { key, request: id, outcome } = upload
  // Une demande terminée quitte la liste des documents : son issue se lit à part, une seule fois.
  const followed = useQuery({
    queryKey: ['import', id],
    queryFn: id !== null && !listed && !outcome ? () => getImportRequest(id) : skipToken,
    refetchInterval: ({ state }) => (state.status === 'error' ? RETRY_MS : isOpen(state.data) ? POLL_MS : false),
  })
  const request = outcome ?? listed ?? followed.data
  useEffect(() => {
    if (request && !isOpen(request)) {
      settleUpload(client, key, request)
    }
  }, [client, key, request])
  const bad = upload.state === 'refused' || upload.state === 'failed' || request?.statut === 'echec'
  return (
    <li aria-atomic="true">
      <strong>{upload.name}</strong> : <span className={bad ? 'error' : undefined}>{describe(upload, request)}</span>
      {followed.isError && !request && <span className="note"> (suivi impossible pour l’instant)</span>}
    </li>
  )
}

/** Dépôt de plusieurs PDF, par glisser-déposer ou par le sélecteur de fichiers (F1). */
export function UploadPanel({ requests }: { requests: ImportRequest[] }) {
  const client = useQueryClient()
  const id = useId()
  const [notice, say] = useNotice()
  const [over, setOver] = useState(false)
  const [refused, setRefused] = useState<string[]>([])
  const { data: uploads = [] } = useQuery<Upload[]>({ queryKey: UPLOADS_KEY, queryFn: skipToken, gcTime: Infinity })

  const failed = uploads.filter((upload) => upload.state === 'failed').map((upload) => upload.key)

  // Un PDF lâché à côté de la zone s'ouvrirait à la place de l'application.
  useEffect(() => {
    const ignore = (event: DragEvent) => {
      event.preventDefault()
    }
    window.addEventListener('dragover', ignore)
    window.addEventListener('drop', ignore)
    return () => {
      window.removeEventListener('dragover', ignore)
      window.removeEventListener('drop', ignore)
    }
  }, [])

  function add(files: FileList | null) {
    const all = [...(files ?? [])]
    const pdfs = all.filter((file) => file.name.toLowerCase().endsWith('.pdf'))
    setRefused(all.filter((file) => !pdfs.includes(file)).map((file) => file.name))
    if (pdfs.length > 0) {
      // Le type déclaré par le système peut manquer ; le contenu est vérifié par le serveur.
      addUploads(client, pdfs)
    }
  }

  return (
    <section aria-label="Importer des fiches">
      {/* Au clavier, le champ de fichier rend le même service. */}
      <div
        className={over ? 'dropzone dropzone--over' : 'dropzone'}
        onDragOver={(event) => {
          event.preventDefault()
          setOver(true)
        }}
        onDragLeave={() => {
          setOver(false)
        }}
        onDrop={(event) => {
          event.preventDefault()
          setOver(false)
          add(event.dataTransfer.files)
        }}
      >
        <label htmlFor={id}>Importer des fiches PDF : déposez-les ici ou choisissez-les</label>
        <input
          id={id}
          type="file"
          accept="application/pdf,.pdf"
          multiple
          onChange={(event) => {
            add(event.target.files)
            event.target.value = '' // le même fichier peut être choisi à nouveau
          }}
        />
      </div>
      {refused.length > 0 && (
        <p role="alert" className="error">
          Seuls les PDF sont acceptés. Ignoré : {refused.join(', ')}.
        </p>
      )}
      {uploads.length > 0 && (
        <ul className="uploads" aria-label="Fichiers envoyés" aria-live="polite">
          {uploads.map((upload) => (
            <UploadLine
              key={upload.key}
              upload={upload}
              listed={requests.find((request) => request.id === upload.request)}
            />
          ))}
        </ul>
      )}
      {failed.length > 0 && (
        <button
          type="button"
          className="secondary"
          onClick={() => {
            retryUploads(client, failed)
            say('Nouvel essai en cours.')
          }}
        >
          Réessayer {plural(failed.length, 'envoi', 'envois')}
        </button>
      )}
      {notice}
    </section>
  )
}
