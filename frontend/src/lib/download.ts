// Exports faits dans le navigateur, à partir des données déjà reçues (F38, ADR 0008).
import type { Result } from '../api/client'
import { header, type Scalar } from './format'

// Un tableur exécute un texte qui commence ainsi comme une formule.
const FORMULA = /^\s*[=+\-@]|^[\t\r]/

function csvCell(value: Scalar): string {
  if (value === null) {
    return ''
  }
  if (typeof value === 'number') {
    return String(value).replace('.', ',')
  }
  if (typeof value === 'boolean') {
    return value ? 'oui' : 'non'
  }
  const text = FORMULA.test(value) ? `'${value}` : value
  // Virgule et tabulation comprises : certains tableurs y coupent les cellules.
  return /[;,\t"\r\n]/.test(text) ? `"${text.replaceAll('"', '""')}"` : text
}

/** CSV lu tel quel par un tableur en français : point-virgule, virgule décimale, UTF-8 annoncé. */
export function toCsv(result: Result): string {
  const lines = [result.columns.map((column) => csvCell(header(column))), ...result.rows.map((row) => row.map(csvCell))]
  return `\uFEFF${lines.map((line) => line.join(';')).join('\r\n')}\r\n`
}

/** « Insertion des diplômés 2026 ? » → « insertion-des-diplomes-2026 ». */
export function fileName(title: string): string {
  const name = title
    .normalize('NFD')
    .replace(/\p{M}/gu, '')
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-|-$/g, '')
  return name.slice(0, 60) || 'export'
}

export function download(name: string, content: Blob): void {
  const url = URL.createObjectURL(content)
  const link = document.createElement('a')
  link.href = url
  link.download = name
  link.click()
  window.setTimeout(() => {
    URL.revokeObjectURL(url)
  }, 10_000)
}

/** Image d'une partie de la page ; ce qui porte `data-export="non"` (boutons) n'y figure pas. */
export async function downloadImage(name: string, node: HTMLElement): Promise<void> {
  const { toBlob } = await import('html-to-image')
  const image = await toBlob(node, {
    pixelRatio: 2,
    skipFonts: true, // polices du système : rien à télécharger
    backgroundColor: getComputedStyle(document.documentElement).backgroundColor,
    filter: (part) => !(part instanceof HTMLElement && part.dataset.export === 'non'),
  })
  if (!image) {
    throw new Error('L’image n’a pas pu être produite.')
  }
  download(name, image)
}
