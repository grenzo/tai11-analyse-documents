import { skipToken, useQuery, useQueryClient } from '@tanstack/react-query'
import { useEffect, useId, useState } from 'react'
import { getImportRequest, type ImportRequest } from '../api/client'
import { addUploads, isOpen, retryUpload, UPLOADS_KEY, type Upload } from '../lib/uploads'

const POLL_MS = 3000
const OUTCOMES: Record<string, string> = {
  extrait: 'importé',
  a_decider: 'importé, à départager',
  doublon: 'doublon d’une fiche déjà importée',
  deja_importe: 'déjà importé',
}

function describe(upload: Upload, request: ImportRequest | undefined): string {
  switch (upload.state) {
    case 'waiting':
      return 'en attente d’envoi'
    case 'sending':
      return 'envoi en cours…'
    case 'known':
      return `déjà importé sous le nom ${upload.known?.nom_fichier ?? upload.name}`
    case 'failed':
      return `refusé : ${upload.error}`
    case 'queued':
      if (request?.statut === 'en_cours') {
        return 'extraction en cours…'
      }
      if (request?.statut === 'echec') {
        return `échec : ${request.detail}`
      }
      if (request?.statut === 'terminee') {
        return OUTCOMES[request.resultat ?? ''] ?? 'terminé'
      }
      return 'envoyé, en attente d’extraction'
  }
}

function UploadLine({ upload, listed }: { upload: Upload; listed: ImportRequest | undefined }) {
  const client = useQueryClient()
  // Une demande terminée quitte la liste des documents : son issue se lit à part.
  const followed = useQuery({
    queryKey: ['import', upload.request],
    queryFn: upload.request !== null && !listed ? () => getImportRequest(Number(upload.request)) : skipToken,
    refetchInterval: (query) => (isOpen(query.state.data) ? POLL_MS : false),
  })
  const request = listed ?? followed.data
  const done = request?.statut === 'terminee'
  useEffect(() => {
    if (done) {
      void client.invalidateQueries({ queryKey: ['documents'] })
    }
  }, [client, done])
  const failed = upload.state === 'failed' || request?.statut === 'echec'
  return (
    <li>
      <strong>{upload.name}</strong> : <span className={failed ? 'error' : undefined}>{describe(upload, request)}</span>
      {upload.state === 'failed' && (
        <>
          {' '}
          <button
            type="button"
            className="secondary"
            aria-label={`Réessayer ${upload.name}`}
            onClick={() => {
              retryUpload(client, upload.key)
            }}
          >
            Réessayer
          </button>
        </>
      )}
    </li>
  )
}

/** Dépôt de plusieurs PDF, par glisser-déposer ou par le sélecteur de fichiers (F1). */
export function UploadPanel({ requests }: { requests: ImportRequest[] }) {
  const client = useQueryClient()
  const id = useId()
  const [over, setOver] = useState(false)
  const [refused, setRefused] = useState<string[]>([])
  const { data: uploads = [] } = useQuery<Upload[]>({ queryKey: UPLOADS_KEY, queryFn: skipToken, gcTime: Infinity })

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
    </section>
  )
}
