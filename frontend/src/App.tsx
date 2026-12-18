import { SessionGate } from './components/SessionGate'
import { QuestionPage } from './pages/QuestionPage'
import { useSession } from './session'

function TopBar() {
  const { session, logout, logoutError } = useSession()
  return (
    <header className="topbar">
      <span className="topbar__name">Fiches CTI et DEFI</span>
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

export default function App() {
  return (
    <SessionGate>
      <a className="skip" href="#contenu">
        Aller au contenu
      </a>
      <TopBar />
      <main id="contenu" className="page">
        <QuestionPage />
      </main>
    </SessionGate>
  )
}
