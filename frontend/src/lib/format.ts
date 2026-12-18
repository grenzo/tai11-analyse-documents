import type { Column, Result } from '../api/client'

export type Scalar = Result['rows'][number][number]

const NUMBER = new Intl.NumberFormat('fr-FR', { maximumFractionDigits: 2 })
const SMALL = new Intl.NumberFormat('fr-FR', { maximumSignificantDigits: 3 }) // 0,054 n'est pas 0,05
const TIME = /^((premiere|derniere|min|max)_)?(campagne|annee|promotion)$/
const IDENTIFIER = /^(document_id|page)$/
const YEAR_WORD = /(^|_)(campagne|annee|promotion)(_|$)/

export const MISSING = '—'

/** Mots des vues `analytics`, sans accent en SQL, tels qu'on les écrit. */
const WORDS = new Map(
  (
    'académie accréditation accréditée année années créateurs définition dernière diplôme durée ' +
    'école écoles élèves équivalents établissement État étranger étrangers études étudiants évolution financières ' +
    'ingénieur ingénieurs libellé médian médiane mobilité périmètre réponses réseau réussite thème thèse thèses ' +
    'unité unités CDI CTI DEFI ECTS ETP HDR'
  )
    .split(' ')
    .map((word) => [word.normalize('NFD').replace(/\p{M}/gu, '').toLowerCase(), word]),
)
WORDS.set('diplomes', 'diplômés') // « diplomes_en_emploi » : des personnes
WORDS.set('socioeco', 'socio-économiques')
WORDS.set('pct', '%')
WORDS.set('eur', '€')

/** « duree_moyenne_ans » → « Durée moyenne ans ». */
export function label(name: string): string {
  const words = name
    .split('_')
    .filter(Boolean)
    .map((word) => WORDS.get(word.toLowerCase()) ?? word)
    .join(' ')
  return words.charAt(0).toUpperCase() + words.slice(1)
}

/** Libellé sans l'unité finale, quand elle est affichée à part. */
export function columnLabel(column: Column): string {
  return label(column.unit ? column.name.replace(/_(pct|eur)$/, '') : column.name)
}

export function isNumeric(column: Column): boolean {
  return column.type === 'integer' || column.type === 'number'
}

/** Colonne qui se lit dans l'ordre du temps : campagne, année, date. */
export function isTime(column: Column): boolean {
  return column.type === 'date' || TIME.test(column.name)
}

/** Colonne numérique qui mesure quelque chose, et non une année ou un identifiant. */
export function isMeasure(column: Column): boolean {
  return isNumeric(column) && !isTime(column) && !IDENTIFIER.test(column.name)
}

/** Années et identifiants : jamais de séparateur de milliers (« 2026 », pas « 2 026 »). */
function isPlain(value: number, name: string): boolean {
  return IDENTIFIER.test(name) || (YEAR_WORD.test(name) && Number.isInteger(value) && value >= 1900 && value <= 2100)
}

export function formatValue(value: Scalar, column: Column): string {
  if (value === null) {
    return MISSING
  }
  if (typeof value === 'boolean') {
    return value ? 'oui' : 'non'
  }
  if (typeof value === 'number') {
    if (isPlain(value, column.name)) {
      return String(value)
    }
    return (Math.abs(value) < 1 ? SMALL : NUMBER).format(value)
  }
  if (column.type === 'date') {
    const date = new Date(value)
    return Number.isNaN(date.getTime()) ? value : date.toLocaleDateString('fr-FR', { timeZone: 'UTC' })
  }
  return value
}

/** Valeur et unité, séparées par une espace insécable. */
export function withUnit(value: Scalar, column: Column): string {
  const text = formatValue(value, column)
  return value === null || !column.unit ? text : `${text}\u00a0${column.unit}`
}

export function header(column: Column): string {
  return column.unit ? `${columnLabel(column)} (${column.unit})` : columnLabel(column)
}

export function plural(count: number, one: string, many: string): string {
  return `${NUMBER.format(count)} ${count > 1 ? many : one}`
}

/** Attente arrondie vers le haut : « 40 secondes », « 12 minutes ». */
export function duration(seconds: number): string {
  return seconds < 60
    ? plural(Math.ceil(seconds), 'seconde', 'secondes')
    : plural(Math.ceil(seconds / 60), 'minute', 'minutes')
}
