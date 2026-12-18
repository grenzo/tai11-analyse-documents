import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useState } from 'react'
import { deleteExample, listExamples, updateExample, type Example } from '../api/client'
import { ErrorBox } from '../components/ErrorBox'
import { ExampleForm } from '../components/ExampleForm'
import { useNotice } from '../components/Notice'
import { SqlBlock } from '../components/SqlBlock'
import { plural } from '../lib/format'

function Item({ example, say }: { example: Example; say: (text: string) => void }) {
  const client = useQueryClient()
  const [editing, setEditing] = useState(false)
  const done = (text: string) => () => {
    say(text)
    return client.invalidateQueries({ queryKey: ['admin', 'examples'] })
  }
  const toggle = useMutation({
    mutationFn: () => updateExample(example.id, { actif: !example.actif }),
    onSuccess: done(example.actif ? 'Exemple mis de côté.' : 'Exemple réactivé.'),
  })
  const remove = useMutation({ mutationFn: () => deleteExample(example.id), onSuccess: done('Exemple supprimé.') })
  const error = toggle.error ?? remove.error
  const busy = toggle.isPending || remove.isPending
  if (editing) {
    return (
      <li className="box">
        <ExampleForm
          initial={example}
          onClose={(saved) => {
            setEditing(false)
            say(saved ? 'Exemple enregistré.' : 'Saisie annulée.')
          }}
        />
      </li>
    )
  }
  return (
    <li className="box">
      <h2>{example.question}</h2>
      <p className="note">
        {example.actif ? 'Utilisé par le moteur' : 'Mis de côté'}, {plural(example.nb_lignes, 'ligne', 'lignes')} à la
        dernière vérification
      </p>
      <SqlBlock sql={example.sql} />
      <div className="toolbar" role="group" aria-label={`Actions : ${example.question}`}>
        <button
          type="button"
          className="secondary"
          onClick={() => {
            setEditing(true)
          }}
        >
          Modifier
        </button>
        <button
          type="button"
          className="secondary"
          disabled={busy}
          onClick={() => {
            toggle.mutate()
          }}
        >
          {example.actif ? 'Mettre de côté' : 'Réactiver'}
        </button>
        <button
          type="button"
          className="secondary"
          disabled={busy}
          onClick={() => {
            if (window.confirm(`Supprimer définitivement l’exemple « ${example.question} » ?`)) {
              remove.mutate()
            }
          }}
        >
          Supprimer
        </button>
      </div>
      {error && (
        <p role="alert" className="error">
          {error.message}
        </p>
      )}
    </li>
  )
}

/** Exemples que le moteur montre au modèle de langage pour l'aider à écrire ses requêtes (F44). */
export function AdminExamples() {
  const [notice, say] = useNotice()
  const [adding, setAdding] = useState(false)
  const examples = useQuery({ queryKey: ['admin', 'examples'], queryFn: listExamples })
  return (
    <section aria-label="Exemples">
      <p>
        Le moteur s’inspire des exemples proches de chaque question. Ceux livrés avec le moteur ne sont pas listés ici.
      </p>
      {notice}
      {adding ? (
        <ExampleForm
          initial={{ question: '', sql: '' }}
          onClose={(saved) => {
            setAdding(false)
            say(saved ? 'Exemple enregistré.' : 'Saisie annulée.')
          }}
        />
      ) : (
        <button
          type="button"
          onClick={() => {
            setAdding(true)
          }}
        >
          Ajouter un exemple
        </button>
      )}
      {examples.isPending && <p role="status">Chargement…</p>}
      {examples.isError && <ErrorBox error={examples.error} onRetry={() => void examples.refetch()} />}
      {examples.isSuccess && (
        <>
          {examples.data.length === 0 && <p className="note">Aucun exemple ajouté pour l’instant.</p>}
          <ul className="plain-list">
            {examples.data.map((example) => (
              <Item key={example.id} example={example} say={say} />
            ))}
          </ul>
        </>
      )}
    </section>
  )
}
