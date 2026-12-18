import { PageTitle } from '../components/PageTitle'
import { ADMIN_TABS, adminHref, type AdminTab } from '../lib/route'
import { AdminActivity } from './AdminActivity'
import { AdminExamples } from './AdminExamples'
import { AdminUsers } from './AdminUsers'

const CONTENT: Record<AdminTab, () => React.ReactNode> = {
  activite: AdminActivity,
  exemples: AdminExamples,
  comptes: AdminUsers,
}

/** Suivi de l'usage, curation des exemples et comptes, pour les administrateurs (F41, F43, F44). */
export default function AdminPage({ tab }: { tab: AdminTab }) {
  const Content = CONTENT[tab]
  return (
    <>
      <PageTitle>Administration</PageTitle>
      <nav aria-label="Administration" className="tabs">
        {(Object.keys(ADMIN_TABS) as AdminTab[]).map((name) => (
          <a key={name} href={adminHref(name)} aria-current={name === tab ? 'page' : undefined}>
            {ADMIN_TABS[name]}
          </a>
        ))}
      </nav>
      <Content />
    </>
  )
}
