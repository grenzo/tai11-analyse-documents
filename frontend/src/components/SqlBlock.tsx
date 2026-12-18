import { useState } from 'react'
import { tokenize } from '../lib/sql'

/** Requête exécutée, repliée par défaut et colorée (F27). */
export function SqlBlock({ sql }: { sql: string }) {
  const [copied, setCopied] = useState(false)
  return (
    <details className="sql">
      <summary>Voir la requête SQL</summary>
      <pre>
        <code>
          {tokenize(sql).map((token, index) => (
            <span key={index} className={`sql--${token.kind}`}>
              {token.text}
            </span>
          ))}
        </code>
      </pre>
      <button
        type="button"
        className="secondary"
        onClick={() => {
          navigator.clipboard.writeText(sql).then(
            () => {
              setCopied(true)
            },
            () => {
              setCopied(false)
            },
          )
        }}
      >
        {copied ? 'Requête copiée' : 'Copier la requête'}
      </button>
    </details>
  )
}
