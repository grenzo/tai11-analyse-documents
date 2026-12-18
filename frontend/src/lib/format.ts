import type { Column, Result } from '../api/client'

export type Scalar = Result['rows'][number][number]

const NUMBER = new Intl.NumberFormat('fr-FR', { maximumFractionDigits: 2 })
// Années et identifiants : jamais de séparateur de milliers (« 2026 », pas « 2 026 »).
const PLAIN = /^(campagne|annee|promotion|document_id|page)(_|$)/

export const MISSING = '—'

/** « taux_emploi_6_mois » → « Taux emploi 6 mois ». */
export function label(name: string): string {
  const words = name.replaceAll('_', ' ').trim()
  return words.charAt(0).toUpperCase() + words.slice(1)
}

export function isNumeric(column: Column): boolean {
  return column.type === 'integer' || column.type === 'number'
}

export function formatValue(value: Scalar, column: Column): string {
  if (value === null) {
    return MISSING
  }
  if (typeof value === 'boolean') {
    return value ? 'oui' : 'non'
  }
  if (typeof value === 'number') {
    return PLAIN.test(column.name) ? String(value) : NUMBER.format(value)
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
  return column.unit ? `${label(column.name)} (${column.unit})` : label(column.name)
}

export function plural(count: number, one: string, many: string): string {
  return `${NUMBER.format(count)} ${count > 1 ? many : one}`
}
