import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { Fragment, useState } from 'react'
import {
  activateDocument,
  listDocuments,
  listIssues,
  pdfUrl,
  type Document,
  type Documents,
  type ImportRequest,
  type Issue,
} from '../api/client'
import { ErrorBox } from '../components/ErrorBox'
import { PageTitle } from '../components/PageTitle'
import { UploadPanel } from '../components/UploadPanel'
import { MISSING, plural } from '../lib/format'
import { isOpen, UPLOADS_KEY, type Upload } from '../lib/uploads'
import { canEdit, useSession } from '../session'

const DAY = new Intl.DateTimeFormat('fr-FR', { dateStyle: 'short', timeStyle: 'short' })
const NUMBER = new Intl.NumberFormat('fr-FR', { maximumFractionDigits: 1 })
const COLUMNS = 9
const STATUS: Record<Document['statut'], string> = {
  en_attente: 'En attente',
  en_cours: 'Extraction en cours',
  extrait: 'Extrait',
  a_decider: 'À départager',
  doublon: 'Doublon',
  erreur: 'Erreur',
}
const GRAVITY = { info: 'Information', avertissement: 'Avertissement', erreur: 'Erreur' }

/** École ou campagne illisible : rien à départager, la fiche n'est rattachée à rien. */
function unknown(document: Document): boolean {
  return document.statut === 'a_decider' && (document.ecole === null || document.campagne === null)
}

function label(document: Document): string {
  return unknown(document) ? 'Non reconnue' : STATUS[document.statut]
}

/** Fiche retenue pour la même école, source et campagne (F4). */
function rival(document: Document, documents: Document[]): Document | undefined {
  return documents.find(
    (other) =>
      other.actif &&
      other.id !== document.id &&
      other.ecole === document.ecole &&
      other.source === document.source &&
      other.campagne === document.campagne,
  )
}

function IssueList({ issues, document, name }: { issues: Issue[]; document: Document; name: string }) {
  return (
    <ul aria-label={name}>
      {issues.map((issue, index) => (
        <li key={index}>
          <strong>{GRAVITY[issue.gravite]}</strong>
          {issue.section_code && `, section ${issue.section_code}`}
          {issue.page !== null && (
            <>
              ,{' '}
              <a href={pdfUrl(document.id, issue.page)} target="_blank" rel="noreferrer">
                page {issue.page}
              </a>
            </>
          )}{' '}
          : {issue.message}
        </li>
      ))}
    </ul>
  )
}

function Issues({ document }: { document: Document }) {
  const issues = useQuery({ queryKey: ['issues', document.id], queryFn: () => listIssues(document.id) })
  if (issues.isPending) {
    return <p role="status">Chargement…</p>
  }
  if (issues.isError) {
    return <ErrorBox error={issues.error} onRetry={() => void issues.refetch()} />
  }
  const notes = issues.data.filter((issue) => issue.gravite === 'info')
  const anomalies = issues.data.filter((issue) => issue.gravite !== 'info')
  return (
    <>
      {anomalies.length === 0 ? (
        <p>Aucune anomalie.</p>
      ) : (
        <IssueList issues={anomalies} document={document} name={`Anomalies de ${document.nom_fichier}`} />
      )}
      {notes.length > 0 && (
        <details>
          <summary>{plural(notes.length, 'information d’extraction', 'informations d’extraction')}</summary>
          <IssueList issues={notes} document={document} name={`Informations de ${document.nom_fichier}`} />
        </details>
      )}
    </>
  )
}

function Row({ document, data, editable }: { document: Document; data: Documents; editable: boolean }) {
  const client = useQueryClient()
  const [open, setOpen] = useState(false)
  const activate = useMutation({
    mutationFn: async () => {
      // La fiche remplacée est nommée d'après une liste relue à l'instant.
      const { documents } = await client.query({ queryKey: ['documents'], queryFn: listDocuments, staleTime: 0 })
      const current = rival(document, documents)
      const replaced = current ? ` à la place de ${current.nom_fichier}` : ''
      if (window.confirm(`Retenir ${document.nom_fichier}${replaced} ? Les réponses utiliseront ses valeurs.`)) {
        await activateDocument(document.id)
        await client.invalidateQueries({ queryKey: ['documents'] })
      }
    },
  })
  const other = rival(document, data.documents)
  const asked = data.demandes.some((request) => request.document_id === document.id && isOpen(request))
  const choosable = document.statut === 'a_decider' && !unknown(document)

  return (
    <Fragment>
      <tr>
        <th scope="row">
          <a href={pdfUrl(document.id, 1)} target="_blank" rel="noreferrer">
            {document.nom_fichier}
          </a>
        </th>
        <td>{document.ecole ?? MISSING}</td>
        <td className="number">{document.campagne ?? MISSING}</td>
        <td>{document.source === 'inconnue' ? MISSING : document.source.toUpperCase()}</td>
        <td>
          <span className={`status status--${document.statut}`}>{label(document)}</span>
          {document.statut === 'extrait' && !document.actif && <span className="note"> (non retenu)</span>}
          {unknown(document) && <span className="note status__detail">Ses valeurs ne sont pas utilisées.</span>}
          {document.detail && <span className="note status__detail">{document.detail}</span>}
        </td>
        <td className="number">{document.actif ? NUMBER.format(document.nb_valeurs) : MISSING}</td>
        <td className="number">
          <button
            type="button"
            className="secondary"
            aria-expanded={open}
            aria-label={`${plural(document.nb_anomalies, 'anomalie', 'anomalies')} : ${document.nom_fichier}`}
            onClick={() => {
              setOpen(!open)
            }}
          >
            {document.nb_anomalies}
          </button>
        </td>
        <td className="number">{document.duree_s === null ? MISSING : `${NUMBER.format(document.duree_s)} s`}</td>
        <td>{DAY.format(new Date(document.importe_le))}</td>
      </tr>
      {choosable && editable && (
        <tr>
          <td colSpan={COLUMNS}>
            <div className="row-detail">
              {other
                ? `${other.nom_fichier} est déjà retenu pour cette école, cette source et cette campagne. `
                : 'Aucune fiche n’est retenue pour cette école, cette source et cette campagne. '}
              <button
                type="button"
                className="secondary"
                disabled={asked || activate.isPending}
                onClick={() => {
                  activate.mutate()
                }}
              >
                {asked ? 'Changement en cours…' : `Retenir ${document.nom_fichier}`}
              </button>
              {activate.isError && (
                <p role="alert" className="error">
                  {activate.error.message}
                </p>
              )}
            </div>
          </td>
        </tr>
      )}
      {open && (
        <tr>
          <td colSpan={COLUMNS}>
            <div className="row-detail">
              <Issues document={document} />
            </div>
          </td>
        </tr>
      )}
    </Fragment>
  )
}

const SLOW_MS = 10 * 60_000

/** Rien n'avance alors qu'une demande attend depuis longtemps : le service d'import est sans doute arrêté. */
function stalled(requests: ImportRequest[], now: number): boolean {
  return (
    !requests.some((request) => request.statut === 'en_cours') &&
    requests.some((request) => request.statut === 'en_attente' && now - Date.parse(request.cree_le) > SLOW_MS)
  )
}

function Requests({ requests, documents }: { requests: ImportRequest[]; documents: Document[] }) {
  if (requests.length === 0) {
    return null
  }
  return (
    <section aria-label="Demandes en cours">
      <h2>Demandes en cours ou en échec</h2>
      <ul>
        {requests.map((request) => (
          <li key={request.id}>
            {request.type === 'import' ? 'Import de ' : 'Choix de '}
            {request.nom_fichier ??
              documents.find((document) => document.id === request.document_id)?.nom_fichier ??
              'fiche inconnue'}{' '}
            :{' '}
            {request.statut === 'echec' ? (
              <span className="error">échec. {request.detail}</span>
            ) : request.statut === 'en_cours' ? (
              'en cours'
            ) : (
              'en attente'
            )}
          </li>
        ))}
      </ul>
    </section>
  )
}

function summary(documents: Document[]): string {
  const counts = new Map<string, number>()
  for (const document of documents) {
    counts.set(label(document), (counts.get(label(document)) ?? 0) + 1)
  }
  const parts = [...counts].map(([name, count]) => `${name.toLowerCase()} : ${String(count)}`)
  return `${plural(documents.length, 'document', 'documents')} (${parts.join(', ')}).`
}

/** Fiches importées, leur état, leurs anomalies, et l'import pour les éditeurs (F1, F4, F5). */
export default function DocumentsPage() {
  const { session } = useSession()
  const client = useQueryClient()
  const editable = canEdit(session)
  const documents = useQuery({
    queryKey: ['documents'],
    queryFn: listDocuments,
    refetchInterval: ({ state }) => {
      const requests = state.data?.demandes ?? []
      if (!requests.some(isOpen)) {
        return false
      }
      return stalled(requests, state.dataUpdatedAt) ? 30_000 : 3000
    },
  })
  const sent = client.getQueryData<Upload[]>(UPLOADS_KEY)?.map((upload) => upload.request) ?? []
  return (
    <>
      <PageTitle>Documents</PageTitle>
      {editable && <UploadPanel requests={documents.data?.demandes ?? []} />}
      {documents.isPending && <p role="status">Chargement…</p>}
      {documents.isError && <ErrorBox error={documents.error} onRetry={() => void documents.refetch()} />}
      {documents.data && (
        <>
          {stalled(documents.data.demandes, documents.dataUpdatedAt) && (
            <p role="status" className="error">
              Les imports n’avancent plus depuis plusieurs minutes : prévenez un administrateur.
            </p>
          )}
          <Requests
            requests={documents.data.demandes.filter((request) => !sent.includes(request.id))}
            documents={documents.data.documents}
          />
          {documents.data.documents.length === 0 ? (
            <p>Aucune fiche importée pour l’instant.</p>
          ) : (
            <>
              <p>{summary(documents.data.documents)}</p>
              {/* eslint-disable-next-line jsx-a11y/no-noninteractive-tabindex -- zone défilante (WCAG 2.1.1) */}
              <div className="table-scroll box" role="region" aria-label="Fiches importées" tabIndex={0}>
                <table>
                  <thead>
                    <tr>
                      <th scope="col">Fiche</th>
                      <th scope="col">École</th>
                      <th scope="col">Campagne</th>
                      <th scope="col">Source</th>
                      <th scope="col">État</th>
                      <th scope="col">Valeurs utilisées</th>
                      <th scope="col">Anomalies</th>
                      <th scope="col">Durée</th>
                      <th scope="col">Importée le</th>
                    </tr>
                  </thead>
                  <tbody>
                    {documents.data.documents.map((document) => (
                      <Row key={document.id} document={document} data={documents.data} editable={editable} />
                    ))}
                  </tbody>
                </table>
              </div>
            </>
          )}
        </>
      )}
    </>
  )
}
