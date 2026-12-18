import { lazy, Suspense } from 'react'
import { SessionGate } from './components/SessionGate'
import { DASHBOARDS_HREF, QUESTION_HREF, useRoute, type Route } from './lib/route'
import { QuestionPage } from './pages/QuestionPage'
import { useSession } from './session'

const DashboardsPage = lazy(() => import('./pages/DashboardsPage'))

function TopBar({ page }: { page: Route['page'] }) {
  const { session, logout, logoutError } = useSession()
  return (
    <header className="topbar">
      <span className="topbar__name">Fiches CTI et DEFI</span>
      {session && (
        <nav aria-label="Pages">
          <a href={QUESTION_HREF} aria-current={page === 'question' ? 'page' : undefined}>
            Question
          </a>
          <a href={DASHBOARDS_HREF} aria-current={page === 'dashboards' ? 'page' : undefined}>
            Tableaux de bord
          </a>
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
  const route: Route = session ? asked : { page: 'question' } // pas de tableaux sans comptes
  return (
    <>
      <a className="skip" href="#contenu">
        Aller au contenu
      </a>
      <TopBar page={route.page} />
      <main id="contenu" className={route.page === 'dashboards' ? 'page page--wide' : 'page'}>
        {/* Gardée en arrière-plan : la réponse affichée survit à un aller-retour. */}
        <div hidden={route.page !== 'question'}>
          <QuestionPage />
        </div>
        {route.page === 'dashboards' && (
          <Suspense fallback={<p role="status">Chargement…</p>}>
            <DashboardsPage id={route.id} />
          </Suspense>
        )}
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
