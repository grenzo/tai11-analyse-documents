// Aides communes aux parcours.
import AxeBuilder from '@axe-core/playwright'
import { expect, type Page } from '@playwright/test'

export const API_PORT = '8010'
export const WEB_PORT = '4173'
/** Mot de passe des comptes d'essai, créés dans une base jetable. */
export const PASSWORD = 'mot de passe des essais'

export type Role = 'lecteur' | 'editeur' | 'admin'

/** Ouvre l'adresse puis se connecte, comme une personne qui suit un lien. */
export async function open(page: Page, role: Role, hash = '#/'): Promise<void> {
  await page.goto(`/${hash}`)
  await page.getByLabel('Adresse électronique').fill(`${role}@exemple.fr`)
  await page.getByLabel('Mot de passe').fill(PASSWORD)
  await page.keyboard.press('Enter')
  await expect(page.getByRole('button', { name: 'Se déconnecter' })).toBeVisible()
}

export async function ask(page: Page, question: string): Promise<void> {
  await page.getByLabel('Votre question').fill(question)
  await page.getByRole('button', { name: 'Poser la question' }).click()
}

export async function pin(page: Page, board: string): Promise<void> {
  await page.getByRole('button', { name: 'Épingler', exact: true }).click()
  await page.getByLabel('Tableau de bord').selectOption('Nouveau tableau…')
  await page.getByLabel('Nom du nouveau tableau').fill(board)
  await page.getByRole('button', { name: 'Épingler la réponse' }).click()
  await page.locator('.pin').getByRole('link', { name: board }).click()
  await expect(page.getByRole('heading', { level: 1, name: board })).toBeVisible()
}

/** Aucune violation axe, en thème clair et sombre (NF15, WCAG 2.2 AA). */
export async function audit(page: Page): Promise<void> {
  for (const colorScheme of ['light', 'dark'] as const) {
    await page.emulateMedia({ colorScheme })
    const { violations } = await new AxeBuilder({ page })
      .withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa', 'best-practice'])
      .analyze()
    const found = violations.map(({ id, nodes }) => `${id} : ${nodes.map((node) => node.target.join(' ')).join(', ')}`)
    expect.soft(found, `thème ${colorScheme}`).toEqual([])
  }
}
