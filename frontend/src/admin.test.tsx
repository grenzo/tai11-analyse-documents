import { fireEvent, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it, vi } from 'vitest'
import type { Document, Example, FeedbackItem, ImportRequest, Statistics, User } from './api/client'
import { EDITOR, open, problem, sent, SESSION, type Replies } from './test-app'

vi.mock('./components/Chart', () => ({
  default: ({ description }: { description: string }) => <div role="img" aria-label={description} />,
}))

const LATER = { timeout: 5000 } // premier chargement de la page, à la demande
const ADMIN = { ...SESSION, user: { ...SESSION.user, role: 'admin' } }
const DOCUMENTS = 'GET /api/v1/documents?limit=1000'

function fiche(id: number, change: Partial<Document> = {}): Document {
  return {
    id,
    nom_fichier: `NICE-${String(id)}.pdf`,
    source: 'cti',
    ecole: 'NICE',
    campagne: 2026,
    statut: 'extrait',
    detail: '',
    actif: true,
    doublon_de: null,
    nb_pages: 12,
    nb_valeurs: 1224,
    nb_anomalies: 2,
    duree_s: 16.1,
    importe_le: '2026-12-18T16:00:00Z',
    ...change,
  }
}

function demande(id: number, change: Partial<ImportRequest> = {}): ImportRequest {
  return {
    id,
    type: 'import',
    nom_fichier: 'a.pdf',
    document_id: null,
    statut: 'en_attente',
    resultat: null,
    detail: '',
    cree_le: '2026-12-18T16:00:00Z',
    ...change,
  }
}

function visit(hash: string, session: object, replies: Replies) {
  window.location.hash = hash
  return open({ 'GET /api/v1/auth/me': { body: session }, ...replies })
}

function pdf(name: string): File {
  return new File(['%PDF-1.7'], name, { type: 'application/pdf' })
}

describe('documents', () => {
  it('montre l’état des fiches et leurs anomalies, sans import pour un lecteur', async () => {
    visit('#/documents', SESSION, {
      [DOCUMENTS]: { body: { documents: [fiche(1), fiche(2, { statut: 'erreur', detail: 'PDF illisible' })], demandes: [] } },
      'GET /api/v1/documents/1/issues?limit=1000': {
        body: [
          { page: 4, section_code: 'II.1', code: 'x', gravite: 'avertissement', message: 'Valeur illisible.' },
          { page: 5, section_code: null, code: 'y', gravite: 'info', message: 'Total calculé.' },
        ],
      },
    })
    expect(await screen.findByText('2 documents (extrait : 1, erreur : 1).', {}, LATER)).toBeInTheDocument()
    expect(screen.getByText('PDF illisible')).toBeInTheDocument()
    expect(screen.queryByLabelText(/Importer des fiches PDF/)).not.toBeInTheDocument()
    expect(screen.queryByRole('link', { name: 'Administration' })).not.toBeInTheDocument()
    await userEvent.click(screen.getByRole('button', { name: '2 anomalies : NICE-1.pdf' }))
    const issues = await screen.findByRole('list', { name: 'Anomalies de NICE-1.pdf' })
    expect(issues).toHaveTextContent('Avertissement, section II.1, page 4 : Valeur illisible.')
    expect(issues).not.toHaveTextContent('Total calculé.')
    expect(screen.getByText('1 information d’extraction')).toBeInTheDocument()
    expect(within(issues).getByRole('link')).toHaveAttribute('href', '/api/v1/documents/1/pdf#page=4')
  })

  it('envoie les PDF l’un après l’autre et suit chacun jusqu’à son issue', async () => {
    let received = 0
    visit('#/documents', EDITOR, {
      [DOCUMENTS]: { body: { documents: [], demandes: [] } },
      'POST /api/v1/documents?nom=a.pdf': () => {
        received += 1
        return { status: 202, body: { demande: demande(5), deja_importe: null } }
      },
      'POST /api/v1/documents?nom=b%20%C3%A9.pdf': () => {
        expect(received).toBe(1)
        return { status: 202, body: { demande: null, deja_importe: fiche(1) } }
      },
      'POST /api/v1/documents?nom=c.pdf': problem(413, 'file_too_large', 'Trop gros', 'La taille maximale est de 20 Mo.'),
      'GET /api/v1/documents/requests/5': { body: demande(5, { statut: 'terminee', resultat: 'a_decider' }) },
    })
    await userEvent.upload(await screen.findByLabelText(/Importer des fiches PDF/, {}, LATER), [
      pdf('a.pdf'),
      pdf('b é.pdf'),
      pdf('c.pdf'),
    ])
    const list = await screen.findByRole('list', { name: 'Fichiers envoyés' })
    expect(await within(list).findByText('importé, décision à prendre : voir le tableau')).toBeInTheDocument()
    expect(await within(list).findByText('déjà importé sous le nom NICE-1.pdf')).toBeInTheDocument()
    expect(await within(list).findByText('refusé. La taille maximale est de 20 Mo.')).toBeInTheDocument()
    const post = sent.find((call) => call.method === 'POST')
    expect(post).toMatchObject({ csrf: 'jeton', type: 'application/pdf' })
    // La liste survit à un aller-retour entre les pages.
    await userEvent.click(screen.getByRole('link', { name: 'Question' }))
    await userEvent.click(screen.getByRole('link', { name: 'Documents' }))
    expect(await screen.findByText('refusé. La taille maximale est de 20 Mo.')).toBeInTheDocument()
    expect(screen.getByText('importé, décision à prendre : voir le tableau')).toBeInTheDocument()
    expect(sent.filter((call) => call.path.endsWith('/requests/5'))).toHaveLength(1) // issue déjà connue
  })

  it('reprend tout seul quand la file d’import était pleine', async () => {
    let tries = 0
    visit('#/documents', EDITOR, {
      [DOCUMENTS]: { body: { documents: [], demandes: [] } },
      'POST /api/v1/documents?nom=a.pdf': () => {
        tries += 1
        return tries === 1
          ? { ...problem(503, 'busy', 'Occupé', 'Trop d’imports.'), headers: { 'Retry-After': '1' } }
          : { status: 202, body: { demande: null, deja_importe: fiche(1) } }
      },
    })
    await userEvent.upload(await screen.findByLabelText(/Importer des fiches PDF/, {}, LATER), [pdf('a.pdf')])
    expect(await screen.findByText(/file d’import pleine/)).toBeInTheDocument()
    expect(await screen.findByText('déjà importé sous le nom NICE-1.pdf', {}, LATER)).toBeInTheDocument()
  })

  it('relance les envois interrompus et montre un import en échec', async () => {
    let failing = true
    visit('#/documents', EDITOR, {
      [DOCUMENTS]: () => ({
        body: { documents: [], demandes: failing ? [] : [demande(5, { statut: 'echec', detail: 'PDF protégé.' })] },
      }),
      'POST /api/v1/documents?nom=a.pdf': () =>
        failing
          ? { status: 502, body: 'passerelle' }
          : { status: 202, body: { demande: demande(5), deja_importe: null } },
    })
    await userEvent.upload(await screen.findByLabelText(/Importer des fiches PDF/, {}, LATER), [pdf('a.pdf')])
    expect(await screen.findByText(/^échec de l’envoi/)).toBeInTheDocument()
    failing = false
    await userEvent.click(screen.getByRole('button', { name: 'Réessayer 1 envoi' }))
    expect(screen.getByText('Nouvel essai en cours.')).toHaveFocus()
    expect(await screen.findByText('échec de l’import. PDF protégé.')).toBeInTheDocument()
  })

  it('distingue une fiche non reconnue et un service d’import arrêté', async () => {
    visit('#/documents', EDITOR, {
      [DOCUMENTS]: {
        body: {
          documents: [fiche(1, { statut: 'a_decider', actif: false, ecole: null, nb_valeurs: 0 })],
          demandes: [demande(5, { cree_le: '2020-01-01T00:00:00Z' })],
        },
      },
    })
    expect(await screen.findByText('1 document (non reconnue : 1).', {}, LATER)).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /^Retenir/ })).not.toBeInTheDocument()
    expect(screen.getByText(/prévenez un administrateur/)).toBeInTheDocument()
  })

  it('refuse un fichier qui n’est pas un PDF déposé à la souris', async () => {
    visit('#/documents', EDITOR, { [DOCUMENTS]: { body: { documents: [], demandes: [] } } })
    const zone = (await screen.findByLabelText(/Importer des fiches PDF/, {}, LATER)).parentElement
    fireEvent.drop(zone ?? document.body, { dataTransfer: { files: [new File(['x'], 'notes.txt')] } })
    expect(await screen.findByRole('alert')).toHaveTextContent('Ignoré : notes.txt.')
    expect(sent.some((call) => call.method === 'POST')).toBe(false)
  })

  it('départage deux fiches de la même école et de la même campagne', async () => {
    let asked = false
    visit('#/documents', EDITOR, {
      [DOCUMENTS]: () => ({
        body: {
          documents: [fiche(1), fiche(2, { statut: 'a_decider', actif: false })],
          demandes: asked ? [demande(9, { type: 'activation', nom_fichier: null, document_id: 2 })] : [],
        },
      }),
      'POST /api/v1/documents/2/activation': () => {
        asked = true
        return { status: 202, body: demande(9, { type: 'activation', nom_fichier: null, document_id: 2 }) }
      },
    })
    const confirm = vi.spyOn(window, 'confirm').mockReturnValue(true)
    await userEvent.click(await screen.findByRole('button', { name: 'Retenir NICE-2.pdf' }, LATER))
    expect(await screen.findByRole('button', { name: 'Changement en cours…' })).toBeDisabled()
    expect(confirm.mock.calls[0]?.[0]).toContain('à la place de NICE-1.pdf')
    expect(screen.getByText('Choix de NICE-2.pdf : en attente')).toBeInTheDocument()
  })
})

const STATISTICS: Statistics = {
  depuis: '2026-11-18T00:00:00Z',
  questions: 40,
  repondues: 30,
  vides: 2,
  clarifications: 3,
  abstentions: 3,
  erreurs: 2,
  taux_succes: 0.8,
  taux_abstention: 0.079,
  cout_usd: 0,
  latence_p50_ms: 2400,
  latence_p95_ms: 8100,
  retours_negatifs_a_traiter: 1,
}
const FEEDBACK: FeedbackItem = {
  request_id: '22222222-2222-4222-8222-222222222222',
  question: 'Combien de thèses ?',
  statut: 'answered',
  sql: 'SELECT 1',
  commentaire: 'Mauvaise campagne',
  cree_le: '2026-12-18T16:00:00Z',
}
const USERS: User[] = [
  { id: 1, email: 'admin@exemple.fr', nom: 'Camille', role: 'admin', actif: true },
  { id: 2, email: 'sacha@exemple.fr', nom: '', role: 'lecteur', actif: true },
]
const EXAMPLE: Example = {
  id: 3,
  question: 'Combien d’écoles ?',
  sql: 'SELECT 1',
  actif: true,
  nb_lignes: 1,
  cree_le: '2026-12-18T16:00:00Z',
  modifie_le: '2026-12-18T16:00:00Z',
}
const ACTIVITY: Replies = {
  'GET /api/v1/admin/stats?days=30': { body: STATISTICS },
  'GET /api/v1/admin/feedback?note=-1&limit=200': { body: [FEEDBACK] },
}

describe('administration', () => {
  it('n’ouvre pas la page à un éditeur', async () => {
    visit('#/administration', EDITOR, {})
    expect(await screen.findByLabelText('Votre question')).toBeVisible()
    expect(screen.queryByRole('heading', { name: 'Administration' })).not.toBeInTheDocument()
  })

  it('affiche les indicateurs de la période', async () => {
    visit('#/administration', ADMIN, {
      ...ACTIVITY,
      'GET /api/v1/admin/stats?days=7': { body: { ...STATISTICS, questions: 4, taux_succes: null } },
    })
    const term = await screen.findByText('Taux de succès', {}, LATER)
    expect(term.nextSibling).toHaveTextContent('80')
    expect(screen.getByText('Latence p95').nextSibling).toHaveTextContent('8,1 s')
    expect(await screen.findByRole('img', { name: /^Barres/ })).toBeInTheDocument()
    await userEvent.selectOptions(screen.getByLabelText('Période'), '7 derniers jours')
    await waitFor(() => {
      expect(screen.getByText('Taux de succès').nextSibling).toHaveTextContent('—')
    })
  })

  it('promeut une réponse en exemple, après le refus d’une mauvaise requête', async () => {
    let tries = 0
    visit('#/administration', ADMIN, {
      ...ACTIVITY,
      'POST /api/v1/admin/examples': () => {
        tries += 1
        return tries === 1
          ? problem(422, 'sql_refused', 'Requête refusée', 'Table inconnue.')
          : { status: 201, body: EXAMPLE }
      },
    })
    await userEvent.click(await screen.findByRole('button', { name: /^En faire un exemple/ }, LATER))
    expect(screen.getByLabelText('Question')).toHaveFocus()
    expect(screen.getByText(/Retirez toute donnée personnelle/)).toBeInTheDocument()
    expect(screen.getByText(/jugée mauvaise/)).toBeInTheDocument()
    await userEvent.click(screen.getByRole('button', { name: 'Enregistrer l’exemple' }))
    expect(await screen.findByRole('alert')).toHaveTextContent('Table inconnue.')
    await userEvent.clear(screen.getByLabelText('Requête SQL'))
    await userEvent.type(screen.getByLabelText('Requête SQL'), 'SELECT 2')
    await userEvent.click(screen.getByRole('button', { name: 'Enregistrer l’exemple' }))
    await waitFor(() => {
      expect(screen.queryByLabelText('Requête SQL')).not.toBeInTheDocument()
    })
    expect(sent.findLast((call) => call.method === 'POST')?.body).toEqual({
      question: 'Combien de thèses ?',
      sql: 'SELECT 2',
      request_id: FEEDBACK.request_id,
    })
  })

  it('marque un retour comme traité', async () => {
    let handled = false
    visit('#/administration', ADMIN, {
      ...ACTIVITY,
      'GET /api/v1/admin/feedback?note=-1&limit=200': () => ({ body: handled ? [] : [FEEDBACK] }),
      [`POST /api/v1/admin/feedback/${FEEDBACK.request_id}/handled`]: () => {
        handled = true
        return { status: 204 }
      },
    })
    await userEvent.click(await screen.findByRole('button', { name: /^Marquer comme traité/ }, LATER))
    expect(await screen.findByText('Aucun retour à traiter.')).toBeInTheDocument()
    expect(screen.getByText('Retour traité.')).toHaveFocus()
  })

  it('met un exemple de côté puis le supprime', async () => {
    let examples = [EXAMPLE]
    visit('#/administration/exemples', ADMIN, {
      'GET /api/v1/admin/examples': () => ({ body: examples }),
      'PATCH /api/v1/admin/examples/3': () => {
        examples = [{ ...EXAMPLE, actif: false }]
        return { body: examples[0] }
      },
      'DELETE /api/v1/admin/examples/3': () => {
        examples = []
        return { status: 204 }
      },
    })
    await userEvent.click(await screen.findByRole('button', { name: 'Mettre de côté' }, LATER))
    expect(await screen.findByRole('button', { name: 'Réactiver' })).toBeInTheDocument()
    expect(sent.find((call) => call.method === 'PATCH')?.body).toEqual({ actif: false })
    vi.spyOn(window, 'confirm').mockReturnValue(true)
    await userEvent.click(screen.getByRole('button', { name: 'Supprimer' }))
    expect(await screen.findByText('Aucun exemple ajouté pour l’instant.')).toBeInTheDocument()
  })

  it('n’envoie que le nom modifié, et demande confirmation avant de donner tous les droits', async () => {
    visit('#/administration/comptes', ADMIN, {
      'GET /api/v1/admin/users': { body: USERS },
      'PATCH /api/v1/admin/users/2': { body: USERS[1] },
    })
    const confirm = vi.spyOn(window, 'confirm').mockReturnValue(false)
    await userEvent.click(await screen.findByRole('button', { name: 'Modifier sacha@exemple.fr' }, LATER))
    await userEvent.selectOptions(screen.getByLabelText('Rôle'), 'Administrateur')
    await userEvent.click(screen.getByRole('button', { name: 'Enregistrer le compte' }))
    expect(confirm).toHaveBeenCalledOnce()
    expect(sent.some((call) => call.method === 'PATCH')).toBe(false)
    await userEvent.selectOptions(screen.getByLabelText('Rôle'), 'Lecteur')
    await userEvent.type(screen.getByLabelText(/^Nom affiché/), 'Sacha')
    await userEvent.click(screen.getByRole('button', { name: 'Enregistrer le compte' }))
    expect(await screen.findByText('Compte enregistré.')).toHaveFocus()
    expect(sent.find((call) => call.method === 'PATCH')?.body).toEqual({ nom: 'Sacha' })
  })

  it('crée un compte et change un rôle sans toucher au reste', async () => {
    visit('#/administration/comptes', ADMIN, {
      'GET /api/v1/admin/users': { body: USERS },
      'POST /api/v1/admin/users': { status: 201, body: USERS[1] },
      'PATCH /api/v1/admin/users/2': problem(409, 'last_admin', 'Refusé', 'Il doit rester un administrateur.'),
    })
    await userEvent.click(await screen.findByRole('button', { name: 'Créer un compte' }, LATER))
    await userEvent.type(screen.getByLabelText('Adresse électronique'), 'lou@exemple.fr')
    await userEvent.type(screen.getByLabelText('Mot de passe'), 'phrase-assez-longue')
    await userEvent.click(screen.getByRole('button', { name: 'Enregistrer le compte' }))
    await userEvent.click(await screen.findByRole('button', { name: 'Modifier sacha@exemple.fr' }))
    expect(sent.find((call) => call.method === 'POST')?.body).toEqual({
      email: 'lou@exemple.fr',
      nom: '',
      role: 'lecteur',
      password: 'phrase-assez-longue',
    })
    await userEvent.selectOptions(screen.getByLabelText('Rôle'), 'Éditeur')
    await userEvent.click(screen.getByRole('button', { name: 'Enregistrer le compte' }))
    expect(await screen.findByRole('alert')).toHaveTextContent('Il doit rester un administrateur.')
    expect(sent.find((call) => call.method === 'PATCH')?.body).toEqual({ role: 'editeur' })
  })
})
