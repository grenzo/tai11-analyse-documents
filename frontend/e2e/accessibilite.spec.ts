// Audit axe des pages et de leurs états, en thème clair et sombre (NF15, WCAG 2.2 AA).
import { expect, test } from '@playwright/test'
import { ask, audit, open, pin } from './app.ts'

test('connexion', async ({ page }) => {
  await page.goto('/')
  await expect(page.getByRole('heading', { name: 'Connexion' })).toBeVisible()
  await audit(page)
})

const ANSWERS = [
  ['indicateur', 'Combien d’enseignants-chercheurs à Marseille ?'],
  ['graphique', 'Évolution des effectifs'],
  ['résultat vide', 'Effectifs en 2019'],
  ['clarification', 'Quelle est la meilleure école ?'],
  ['abstention', 'Quelle météo demain ?'],
] as const

for (const [name, question] of ANSWERS) {
  test(`question : ${name}`, async ({ page }) => {
    await open(page, 'lecteur')
    await ask(page, question)
    await expect(page.getByRole('article')).toBeVisible()
    if (name === 'graphique') {
      await expect(page.locator('.chart svg text').first()).toBeVisible()
    }
    await audit(page)
  })
}

test('question : panne', async ({ page }) => {
  await open(page, 'lecteur')
  await ask(page, 'Simuler une panne')
  await expect(page.getByRole('alert')).toBeVisible()
  await audit(page)
})

test('tableaux de bord', async ({ page }) => {
  await open(page, 'editeur')
  await ask(page, 'Évolution des effectifs')
  await pin(page, 'Audit')
  // La page Question reste montée, masquée, avec son propre graphique.
  await expect(page.locator('.widget .chart svg text').first()).toBeVisible()
  await audit(page)
  await page.getByRole('button', { name: /^Actions : / }).click()
  await audit(page)
  await page.getByRole('link', { name: 'Tableaux de bord', exact: true }).click()
  await expect(page.getByRole('heading', { level: 1, name: 'Tableaux de bord' })).toBeVisible()
  await audit(page)
})

test('documents, avant tout import', async ({ page }) => {
  await open(page, 'editeur', '#/documents')
  await expect(page.getByLabel(/Importer des fiches PDF/)).toBeVisible()
  await audit(page)
})

test('administration', async ({ page }) => {
  await open(page, 'admin', '#/administration')
  await expect(page.getByText('Taux de succès', { exact: true })).toBeVisible()
  await audit(page)
  await page.getByRole('link', { name: 'Exemples' }).click()
  await page.getByRole('button', { name: 'Ajouter un exemple' }).click()
  await audit(page)
  await page.getByRole('link', { name: 'Comptes' }).click()
  await page.getByRole('button', { name: 'Modifier lecteur@exemple.fr' }).click()
  await audit(page)
})
