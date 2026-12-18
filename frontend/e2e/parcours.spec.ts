// Les cinq parcours critiques (SPEC §10) : importer un PDF, poser une question, voir la confiance
// et les sources, épingler, recharger le tableau de bord.
import { expect, test } from '@playwright/test'
import { fileURLToPath } from 'node:url'
import { ask, audit, open, pin } from './app.ts'

const PDF = fileURLToPath(new URL('../../documents_brut/ENSIM-cti-2025.pdf', import.meta.url))

test('importer un PDF', async ({ page }) => {
  test.setTimeout(180_000) // l'extraction prend une quinzaine de secondes, davantage en CI
  await open(page, 'editeur', '#/documents')
  await page.getByLabel(/Importer des fiches PDF/).setInputFiles(PDF)
  const sent = page.getByRole('list', { name: 'Fichiers envoyés' })
  await expect(sent.getByText('importé', { exact: true })).toBeVisible({ timeout: 150_000 })

  const row = page.getByRole('row', { name: /ENSIM-cti-2025\.pdf/ })
  await expect(row.getByText('Extrait')).toBeVisible()
  await expect(row.getByRole('cell', { name: 'CTI', exact: true })).toBeVisible()
  const link = await row.getByRole('link', { name: 'ENSIM-cti-2025.pdf' }).getAttribute('href')
  const source = await page.request.get(String(link))
  expect(source.headers()['content-type']).toContain('application/pdf')

  await page.getByLabel(/Importer des fiches PDF/).setInputFiles(PDF)
  await expect(sent.getByText('déjà importé', { exact: true })).toBeVisible()

  await row.getByRole('button', { name: /anomalies? : / }).click()
  await audit(page)
})

test('poser une question au clavier', async ({ page }) => {
  await open(page, 'lecteur')
  await page.getByLabel('Votre question').focus()
  await page.keyboard.type('Combien d’enseignants-chercheurs à Marseille ?')
  await page.keyboard.press('Tab')
  await page.keyboard.press('Enter')
  await expect(page.getByRole('article')).toContainText('124')
})

test('voir la confiance et les sources', async ({ page }) => {
  await open(page, 'lecteur')
  await ask(page, 'Combien d’enseignants-chercheurs à Marseille ?')
  const answer = page.getByRole('article')
  await expect(answer.getByText(/confiance/i).first()).toBeVisible()
  const source = answer.getByRole('region', { name: 'Sources' }).getByRole('link').first()
  await expect(source).toHaveAttribute('href', /\/api\/v1\/documents\/\d+\/pdf#page=\d+$/)
  await answer.getByText('Voir la requête SQL').click()
  await expect(answer.getByText(/FROM analytics\.personnels/)).toBeVisible()
})

test('épingler, puis recharger le tableau de bord', async ({ page }) => {
  await open(page, 'editeur')
  await ask(page, 'Combien d’enseignants-chercheurs à Marseille ?')
  await pin(page, 'Rentrée 2026')
  const widget = page.getByRole('article')
  await expect(widget).toContainText('124')

  await page.reload()
  await expect(page.getByRole('heading', { level: 1, name: 'Rentrée 2026' })).toBeVisible()
  await expect(widget).toHaveCount(1)
  await expect(widget).toContainText('124')
})

test('un titre piégé reste du texte (T10)', async ({ page }) => {
  let executed = false
  page.on('dialog', (dialog) => {
    executed = true
    void dialog.dismiss()
  })
  const trap = '<img src=x onerror=alert(1)><script>alert(2)</script>'
  await open(page, 'editeur')
  await ask(page, trap)
  await expect(page.getByRole('article')).toBeVisible()
  await pin(page, trap)
  await expect(page.getByRole('article')).toContainText(trap)
  await page.reload()
  await expect(page.getByRole('article')).toContainText(trap)
  expect(executed).toBe(false)
})
