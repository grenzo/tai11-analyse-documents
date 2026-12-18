import { lazy, Suspense } from 'react'
import { SessionGate } from './components/SessionGate'
import { adminHref, DASHBOARDS_HREF, DOCUMENTS_HREF, QUESTION_HREF, useRoute, type Route } from './lib/route'
import { QuestionPage } from './pages/QuestionPage'
import { useSession } from './session'

const DashboardsPage = lazy(() => import('./pages/DashboardsPage'))
const DocumentsPage = lazy(() => import('./pages/DocumentsPage'))
const AdminPage = lazy(() => import('./pages/AdminPage'))

function TopBar({ page }: { page: Route['page'] }) {
  const { session, logout, logoutError } = useSession()
  const links: [Route['page'], string, string][] = [
    ['question', QUESTION_HREF, 'Question'],
    ['dashboards', DASHBOARDS_HREF, 'Tableaux de bord'],
    ['documents', DOCUMENTS_HREF, 'Documents'],
  ]
  if (session?.user.role === 'admin') {
    links.push(['admin', adminHref('activite'), 'Administration'])
  }
  return (
    <header className="topbar">
      <span className="topbar__name">Fiches CTI et DEFI</span>
      {session && (
        <nav aria-label="Pages">
          {links.map(([name, href, text]) => (
            <a key={name} href={href} aria-current={page === name ? 'page' : undefined}>
              {text}
            </a>
          ))}
        </nav>
      )}
      {session ? (
        <span className="topbar__account">
          {session.user.nom || session.user.email}
          <button type="button" className="secondary" onClick={logout}>
            Se déconnecter
          </button>
        </span>
      ) : (
        <span className="topbar__account">Mode démonstration : réponses simulées ou non enregistrées</span>
      )}
      {logoutError && (
        <p role="alert" className="error topbar__error">
          La déconnexion a échoué : votre session est toujours ouverte. {logoutError.message}
        </p>
      )}
    </header>
  )
}

function Pages() {
  const { session } = useSession()
  const asked = useRoute()
  // Sans compte, seulement les questions ; l'administration est vérifiée par l'API à chaque appel.
  const open = session !== null && (asked.page !== 'admin' || session.user.role === 'admin')
  const route: Route = open ? asked : { page: 'question' }
  return (
    <>
      <a className="skip" href="#contenu">
        Aller au contenu
      </a>
      <TopBar page={route.page} />
      <main id="contenu" className={route.page === 'dashboards' || route.page === 'documents' ? 'page page--wide' : 'page'}>
        {/* Gardée en arrière-plan : la réponse affichée survit à un aller-retour. */}
        <div hidden={route.page !== 'question'}>
          <QuestionPage />
        </div>
        <Suspense fallback={<p role="status">Chargement…</p>}>
          {route.page === 'dashboards' && <DashboardsPage id={route.id} />}
          {route.page === 'documents' && <DocumentsPage />}
          {route.page === 'admin' && <AdminPage tab={route.tab} />}
        </Suspense>
      </main>
    </>
  )
}

export default function App() {
  return (
    <SessionGate>
      <Pages />
    </SessionGate>
  )
}
