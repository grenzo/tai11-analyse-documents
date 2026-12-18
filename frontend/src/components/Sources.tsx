import { pdfUrl, type Source } from '../api/client'
import { useSession } from '../session'

/** Fiches d'où viennent les valeurs ; chaque lien ouvre le PDF à la page citée (F28). */
export function Sources({ sources }: { sources: Source[] }) {
  const { session } = useSession()
  return (
    <section aria-label="Sources">
      <h3>Sources</h3>
      <ul className="sources">
        {sources.map((source) => {
          const text = `${source.title}, page ${String(source.page)}`
          return (
            <li key={`${String(source.document_id)}-${String(source.page)}`}>
              {session ? (
                <a href={pdfUrl(source.document_id, source.page)} target="_blank" rel="noreferrer">
                  {text} <span className="visually-hidden">(PDF, nouvel onglet)</span>
                </a>
              ) : (
                text
              )}
            </li>
          )
        })}
      </ul>
    </section>
  )
}
