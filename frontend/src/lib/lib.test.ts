import { describe, expect, it } from 'vitest'
import type { Column, Result } from '../api/client'
import { availableTypes, chartOption, initialSpec, prepare, type ChartSpec } from './chart'
import { formatValue, header, label, withUnit } from './format'
import { tokenize } from './sql'

const ECOLE: Column = { name: 'nom_ecole', type: 'text', unit: null }
const CAMPAGNE: Column = { name: 'campagne', type: 'integer', unit: null }
const TAUX: Column = { name: 'taux_pct', type: 'number', unit: '%' }
const EFFECTIF: Column = { name: 'effectif', type: 'integer', unit: null }

function result(columns: Column[], rows: Result['rows']): Result {
  return { columns, rows, row_count: rows.length, truncated: false }
}

function spec(fields: Partial<ChartSpec>): ChartSpec {
  return { type: 'bar', x: 'nom_ecole', y: 'effectif', series: null, ...fields }
}

describe('format', () => {
  it('écrit les nombres à la française, sauf les années', () => {
    expect(formatValue(12345.678, EFFECTIF)).toBe('12\u202f345,68')
    expect(formatValue(2026, CAMPAGNE)).toBe('2026')
    expect(withUnit(91.5, TAUX)).toBe('91,5\u00a0%')
    expect(withUnit(null, TAUX)).toBe('—')
  })

  it('rend leurs accents et leurs sigles aux noms de colonnes', () => {
    expect(label('nom_ecole')).toBe('Nom école')
    expect(label('ecole')).toBe('École')
    expect(label('diplomes_en_emploi')).toBe('Diplômés en emploi')
    expect(label('enseignants_chercheurs_etp')).toBe('Enseignants chercheurs ETP')
    expect(header({ name: 'taux_reussite_pct', type: 'number', unit: '%' })).toBe('Taux réussite (%)')
    expect(label('taux_reussite_pct')).toBe('Taux réussite %')
  })
})

describe('sql', () => {
  it('colore sans changer le texte', () => {
    const sql = `SELECT "Nom", 'l''été -- non', 12.5 FROM personnels -- fin\nWHERE année = 2026 /* x */`
    const tokens = tokenize(sql)
    expect(tokens.map((token) => token.text).join('')).toBe(sql)
    const kinds = (kind: string) => tokens.filter((token) => token.kind === kind).map((token) => token.text)
    expect(kinds('keyword')).toEqual(['SELECT', 'FROM', 'WHERE'])
    expect(kinds('string')).toEqual(["'l''été -- non'"])
    expect(kinds('comment')).toEqual(['-- fin', '/* x */'])
  })
})

describe('graphique', () => {
  const years = result(
    [ECOLE, CAMPAGNE, EFFECTIF],
    [
      ['Nice', 2026, 10],
      ['Nice', 2024, 8],
      ['Lyon', 2026, 5],
    ],
  )

  it('propose un indicateur pour une ligne, des tracés pour plusieurs', () => {
    expect(availableTypes(result([ECOLE, EFFECTIF], [['Nice', 1]]))).toEqual(['kpi', 'table'])
    expect(availableTypes(years)).toContain('line')
    expect(availableTypes(result([ECOLE], [['Nice'], ['Lyon']]))).toEqual(['table'])
    expect(initialSpec(years, null)).toMatchObject({ type: 'table', y: 'effectif' })
  })

  it('met les années dans l’ordre et laisse un trou pour une donnée absente', () => {
    const prepared = prepare(years, spec({ type: 'line', x: 'campagne', series: 'nom_ecole' }))
    expect(prepared).toMatchObject({
      plot: {
        categories: ['2024', '2026'],
        series: [
          { name: 'Lyon', values: [null, 5] },
          { name: 'Nice', values: [8, 10] },
        ],
      },
    })
  })

  it.each([
    ['deux valeurs pour une école', years, spec({}), /plusieurs valeurs/],
    ['la même colonne deux fois', years, spec({ x: 'effectif' }), /deux colonnes différentes/],
    [
      'des pourcentages en secteurs',
      result([ECOLE, TAUX], [['Nice', 90], ['Lyon', 80]]),
      spec({ type: 'pie', y: 'taux_pct' }),
      /parts d’un total/,
    ],
    [
      'trop de séries',
      result([ECOLE, CAMPAGNE, EFFECTIF], Array.from({ length: 9 }, (_, i) => [`É${String(i)}`, 2026, i])),
      spec({ x: 'campagne', series: 'nom_ecole' }),
      /Trop de séries/,
    ],
  ])('refuse un tracé trompeur : %s', (_, data, choice, message) => {
    const prepared = prepare(data, choice)
    expect('problem' in prepared && prepared.problem).toMatch(message)
  })

  it('part de zéro pour des barres', () => {
    const prepared = prepare(result([ECOLE, EFFECTIF], [['Nice', 90], ['Lyon', 95]]), spec({}))
    if ('problem' in prepared) {
      throw new Error(prepared.problem)
    }
    expect(chartOption(prepared.plot, 'bar', 'light')).toMatchObject({ yAxis: { scale: false } })
  })

  it('nomme chaque barre, à l’horizontale quand les noms ne tiennent pas côte à côte', () => {
    const rows: Result['rows'] = [['Polytech Sorbonne', 159], ['Polytech Lille', 137], ['Polytech Marseille', 124]]
    const prepared = prepare(result([ECOLE, EFFECTIF], rows), spec({}))
    if ('problem' in prepared) {
      throw new Error(prepared.problem)
    }
    const names = { type: 'category', axisLabel: { interval: 0 } }
    expect(chartOption(prepared.plot, 'bar', 'light')).toMatchObject({ xAxis: names })
    expect(chartOption(prepared.plot, 'bar', 'light', true)).toMatchObject({ yAxis: names })
  })
})
