import { useState } from 'react'
import type { Result } from '../api/client'
import { formatValue, header, isNumeric, plural } from '../lib/format'

const PAGE_SIZE = 10

/** Résultat en tableau paginé (F24) ; il porte toutes les valeurs du graphique (NF15). */
export function ResultTable({ result, caption }: { result: Result; caption: string }) {
  const [asked, setPage] = useState(0)
  const pages = Math.max(1, Math.ceil(result.rows.length / PAGE_SIZE))
  const page = Math.min(asked, pages - 1) // le résultat a pu raccourcir
  const start = page * PAGE_SIZE
  return (
    <div>
      {/* Défilement horizontal atteignable au clavier quand le tableau est large. */}
      {/* eslint-disable-next-line jsx-a11y/no-noninteractive-tabindex -- zone défilante (WCAG 2.1.1) */}
      <div className="table-scroll" role="region" aria-label="Tableau des résultats" tabIndex={0}>
        <table>
          <caption className="visually-hidden">{caption}</caption>
          <thead>
            <tr>
              {result.columns.map((column) => (
                <th key={column.name} scope="col" className={isNumeric(column) ? 'number' : undefined}>
                  {header(column)}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {result.rows.slice(start, start + PAGE_SIZE).map((row, index) => (
              <tr key={start + index}>
                {result.columns.map((column, position) => (
                  <td key={column.name} className={isNumeric(column) ? 'number' : undefined}>
                    {formatValue(row[position] ?? null, column)}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <div className="pager">
        <span aria-live="polite">
          {pages > 1
            ? `Lignes ${String(start + 1)} à ${String(Math.min(start + PAGE_SIZE, result.rows.length))} sur ${String(result.rows.length)}`
            : plural(result.rows.length, 'ligne', 'lignes')}
        </span>
        {pages > 1 && (
          <>
            <button
              type="button"
              className="secondary"
              disabled={page === 0}
              onClick={() => {
                setPage(page - 1)
              }}
            >
              Précédent
            </button>
            <button
              type="button"
              className="secondary"
              disabled={page === pages - 1}
              onClick={() => {
                setPage(page + 1)
              }}
            >
              Suivant
            </button>
          </>
        )}
      </div>
    </div>
  )
}
