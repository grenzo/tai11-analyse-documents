import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useEffect, useId, useRef, useState, type SubmitEvent } from 'react'
import { createUser, listUsers, updateUser, type Role, type User } from '../api/client'
import { ErrorBox } from '../components/ErrorBox'
import { useSession } from '../session'

const ROLES: Record<Role, string> = { lecteur: 'Lecteur', editeur: 'Éditeur', admin: 'Administrateur' }
const MIN_PASSWORD = 12

function UserForm({ user, onClose }: { user: User | null; onClose: () => void }) {
  const { session } = useSession()
  const client = useQueryClient()
  const id = useId()
  const first = useRef<HTMLInputElement>(null)
  const [email, setEmail] = useState('')
  const [nom, setNom] = useState(user?.nom ?? '')
  const [role, setRole] = useState<Role>(user?.role ?? 'lecteur')
  const [actif, setActif] = useState(user?.actif ?? true)
  const [password, setPassword] = useState('')
  useEffect(() => {
    first.current?.focus()
  }, [])
  const save = useMutation({
    gcTime: 0, // le mot de passe saisi ne reste pas en mémoire
    mutationFn: () =>
      user
        ? updateUser(user.id, { nom, role, actif, password: password || null })
        : createUser({ email, nom, role, password }),
    onSuccess: () => {
      void client.invalidateQueries({ queryKey: ['admin', 'users'] })
      onClose()
    },
  })

  function submit(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault()
    if (!save.isPending) {
      save.mutate()
    }
  }

  return (
    <form onSubmit={submit} className="panel" aria-label={user ? `Modifier ${user.email}` : 'Nouveau compte'}>
      {!user && (
        <>
          <label htmlFor={`${id}-email`}>Adresse électronique</label>
          <input
            ref={first}
            id={`${id}-email`}
            type="email"
            required
            maxLength={320}
            autoComplete="off"
            value={email}
            onChange={(event) => {
              setEmail(event.target.value)
            }}
          />
        </>
      )}
      <label htmlFor={`${id}-nom`}>Nom affiché (facultatif)</label>
      <input
        ref={user ? first : undefined}
        id={`${id}-nom`}
        maxLength={120}
        autoComplete="off"
        value={nom}
        onChange={(event) => {
          setNom(event.target.value)
        }}
      />
      <label htmlFor={`${id}-role`}>Rôle</label>
      <select
        id={`${id}-role`}
        value={role}
        onChange={(event) => {
          setRole(event.target.value as Role)
        }}
      >
        {(Object.keys(ROLES) as Role[]).map((code) => (
          <option key={code} value={code}>
            {ROLES[code]}
          </option>
        ))}
      </select>
      <label htmlFor={`${id}-password`}>{user ? 'Nouveau mot de passe (vide : inchangé)' : 'Mot de passe'}</label>
      <input
        id={`${id}-password`}
        type="password"
        required={!user}
        minLength={MIN_PASSWORD}
        maxLength={256}
        autoComplete="new-password"
        aria-describedby={`${id}-password-help`}
        value={password}
        onChange={(event) => {
          setPassword(event.target.value)
        }}
      />
      <p id={`${id}-password-help`} className="note">
        Au moins {MIN_PASSWORD} caractères.
      </p>
      {user && (
        <label className="check">
          <input
            type="checkbox"
            checked={actif}
            onChange={() => {
              setActif(!actif)
            }}
          />{' '}
          Compte ouvert
        </label>
      )}
      {user && user.id === session?.user.id && (
        <p className="note">C’est votre compte : changer son rôle ou son mot de passe ferme votre session.</p>
      )}
      {save.isError && (
        <p role="alert" className="error">
          {save.error.message}
        </p>
      )}
      <div className="toolbar">
        <button type="submit">{save.isPending ? 'Enregistrement…' : 'Enregistrer le compte'}</button>
        <button type="button" className="secondary" onClick={onClose}>
          Annuler
        </button>
      </div>
    </form>
  )
}

/** Comptes et rôles (F41) ; un compte se ferme, il ne se supprime pas. */
export function AdminUsers() {
  const [edited, setEdited] = useState<User | 'new' | null>(null)
  const users = useQuery({ queryKey: ['admin', 'users'], queryFn: listUsers })
  const close = () => {
    setEdited(null)
  }
  return (
    <section aria-label="Comptes">
      <p className="note">
        Un lecteur pose des questions et lit les tableaux partagés ; un éditeur crée aussi des tableaux et importe des
        fiches ; un administrateur gère en plus les comptes et les exemples.
      </p>
      {edited === null ? (
        <button
          type="button"
          onClick={() => {
            setEdited('new')
          }}
        >
          Créer un compte
        </button>
      ) : (
        <UserForm key={edited === 'new' ? 'new' : edited.id} user={edited === 'new' ? null : edited} onClose={close} />
      )}
      {users.isPending && <p role="status">Chargement…</p>}
      {users.isError && <ErrorBox error={users.error} onRetry={() => void users.refetch()} />}
      {users.isSuccess && (
        // eslint-disable-next-line jsx-a11y/no-noninteractive-tabindex -- zone défilante (WCAG 2.1.1)
        <div className="table-scroll box" role="region" aria-label="Liste des comptes" tabIndex={0}>
          <table>
            <thead>
              <tr>
                <th scope="col">Adresse</th>
                <th scope="col">Nom</th>
                <th scope="col">Rôle</th>
                <th scope="col">État</th>
                <th scope="col">Action</th>
              </tr>
            </thead>
            <tbody>
              {users.data.map((user) => (
                <tr key={user.id}>
                  <th scope="row">{user.email}</th>
                  <td>{user.nom}</td>
                  <td>{ROLES[user.role]}</td>
                  <td>{user.actif ? 'Ouvert' : 'Fermé'}</td>
                  <td>
                    <button
                      type="button"
                      className="secondary"
                      aria-label={`Modifier ${user.email}`}
                      onClick={() => {
                        setEdited(user)
                      }}
                    >
                      Modifier
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </section>
  )
}
