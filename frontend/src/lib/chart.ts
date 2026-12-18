// Du résultat au graphique (F24) : choix possibles, refus des tracés trompeurs, options ECharts.
import type { EChartsCoreOption } from 'echarts/core'
import type { ChartSuggestion, Column, Result } from '../api/client'
import { formatValue, header, isMeasure, isTime, label, withUnit, type Scalar } from './format'

export type ChartType = ChartSuggestion['type']
export interface ChartSpec {
  type: ChartType
  x: string | null
  y: string | null
  series: string | null
}

export const CHART_LABELS: Record<ChartType, string> = {
  bar: 'Barres',
  line: 'Lignes',
  pie: 'Secteurs',
  kpi: 'Indicateur',
  table: 'Tableau seul',
}

/** Palette vérifiée pour les daltonismes courants : l'ordre des teintes en fait partie. */
export const THEMES = {
  light: {
    series: ['#257de0', '#f47230', '#00b894', '#f2a600', '#ee7fac', '#008a17', '#6a4ce2', '#ec4647'],
    surface: '#ffffff',
    ink: '#191919',
    muted: '#666666',
    grid: '#e7e7e7',
  },
  dark: {
    series: ['#338ced', '#e76624', '#00a888', '#d28e05', '#e24d8b', '#0aac23', '#9887ef', '#eb6263'],
    surface: '#191919',
    ink: '#efefef',
    muted: '#9c9c9c',
    grid: '#303030',
  },
} as const
export type Theme = keyof typeof THEMES

// Police nommée, comme dans index.css : ECharts mesure les textes, ce que « inherit » ne permet pas.
const FONT = "system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif"

export const MAX_SERIES = 8
const MAX_CATEGORIES = 40
const MAX_SLICES = 8
const MAX_LABELLED = 15
const HORIZONTAL_FROM = 6
// Taux, montants, durées et moyennes ne s'additionnent pas : jamais de secteurs.
const NOT_ADDITIVE_UNITS = new Set(['%', '€', 'ans', 'mois'])
const NOT_ADDITIVE_NAMES = /(^|_)(taux|part|ratio|moyenne?|mediane?|duree|salaire)(_|$)/
const MAX_AXIS_CHARACTERS = 60 // au-delà, les noms se chevauchent côte à côte

interface Plot {
  x: Column
  y: Column
  categories: string[]
  series: { name: string; values: (number | null)[] }[]
}

function find(result: Result, name: string | null): number {
  return name === null ? -1 : result.columns.findIndex((column) => column.name === name)
}

function cell(row: Scalar[], index: number): Scalar {
  return row[index] ?? null
}

export function measures(result: Result): Column[] {
  return result.columns.filter(isMeasure)
}

/** Point de départ : la suggestion du moteur, complétée pour pouvoir changer de type. */
export function initialSpec(result: Result, suggestion: ChartSuggestion | null): ChartSpec {
  const y = suggestion?.y ?? measures(result)[0]?.name ?? null
  const varies = (index: number) => new Set(result.rows.map((row) => row[index])).size > 1
  const time = result.columns.find((column, index) => isTime(column) && varies(index))
  const x = suggestion?.x ?? (time ?? result.columns.find((column) => column.name !== y))?.name ?? null
  return { type: suggestion?.type ?? 'table', x, y, series: suggestion?.series ?? null }
}

/** Types qui ont un sens pour ce résultat ; le tableau reste toujours affiché. */
export function availableTypes(result: Result): ChartType[] {
  if (measures(result).length === 0 || result.rows.length === 0) {
    return ['table']
  }
  if (result.rows.length === 1) {
    return ['kpi', 'table']
  }
  return result.columns.some(isTime) ? ['bar', 'line', 'pie', 'table'] : ['bar', 'pie', 'table']
}

/** Réglage enregistré, ramené au tableau si les données actuelles ne permettent plus ce tracé. */
export function effectiveSpec(result: Result, spec: ChartSpec): ChartSpec {
  return availableTypes(result).includes(spec.type) ? spec : { ...spec, type: 'table' }
}

/** Change de type ; une courbe se place sur le temps, avec l'ancien axe en séries. */
export function withType(result: Result, spec: ChartSpec, type: ChartType): ChartSpec {
  const time = result.columns.find(isTime)
  const x = result.columns[find(result, spec.x)]
  if (type !== 'line' || !time || (x && isTime(x))) {
    return { ...spec, type }
  }
  return { ...spec, type, x: time.name, series: spec.series && spec.series !== time.name ? spec.series : spec.x }
}

/** Change une colonne sans jamais laisser la même à deux places. */
export function withColumn(spec: ChartSpec, place: 'x' | 'y' | 'series', name: string | null): ChartSpec {
  const next = { ...spec, [place]: name }
  if (place !== 'series' && next.x === next.y) {
    next[place === 'x' ? 'y' : 'x'] = spec[place]
  }
  if (next.series === next.x || next.series === next.y) {
    next.series = null
  }
  return next
}

type Prepared = { plot: Plot } | { problem: string }

/** Données du tracé, ou la raison pour laquelle il serait trompeur ou illisible. */
export function prepare(result: Result, spec: ChartSpec): Prepared {
  const [xi, yi, si] = [find(result, spec.x), find(result, spec.y), find(result, spec.series)]
  const [x, y] = [result.columns[xi], result.columns[yi]]
  if (!x || !y || xi === yi) {
    return { problem: 'Choisissez deux colonnes différentes, dont une numérique pour les valeurs.' }
  }
  if (spec.type === 'line' && !isTime(x)) {
    return { problem: 'Une courbe montre une évolution : choisissez une année dans « Par », ou des barres.' }
  }
  const points = new Map<string, Map<string, number | null>>()
  const keys = new Map<string, Scalar>()
  for (const row of result.rows) {
    const category = formatValue(cell(row, xi), x)
    const column = si >= 0 ? result.columns[si] : undefined
    const name = column ? formatValue(cell(row, si), column) : header(y)
    const value = cell(row, yi)
    keys.set(category, cell(row, xi))
    const values = points.get(name) ?? new Map<string, number | null>()
    if (values.has(category)) {
      return {
        problem: `« ${category} » a plusieurs valeurs : choisissez une colonne de séries, ou lisez le tableau.`,
      }
    }
    values.set(category, typeof value === 'number' ? value : null)
    points.set(name, values)
  }
  const categories = [...keys.keys()]
  if (spec.type === 'line') {
    // Un axe de temps se lit de gauche à droite, quel que soit l'ordre des lignes.
    categories.sort((a, b) => {
      const [ka, kb] = [keys.get(a) ?? null, keys.get(b) ?? null]
      return typeof ka === 'number' && typeof kb === 'number' ? ka - kb : a.localeCompare(b, 'fr')
    })
  }
  if (categories.length > MAX_CATEGORIES) {
    return { problem: `Trop de valeurs pour un graphique lisible (${String(categories.length)}) : lisez le tableau.` }
  }
  if (points.size > MAX_SERIES) {
    return { problem: `Trop de séries pour un graphique lisible (${String(points.size)}) : lisez le tableau.` }
  }
  // Ordre alphabétique : une série garde sa couleur quand les lignes changent d'ordre.
  const names = [...points.keys()].sort((a, b) => a.localeCompare(b, 'fr'))
  const series = names.map((name) => ({
    name,
    values: categories.map((category) => points.get(name)?.get(category) ?? null),
  }))
  if (spec.type === 'pie') {
    const values = series[0]?.values ?? []
    if (series.length > 1) {
      return { problem: 'Des secteurs montrent une seule série : retirez la colonne de séries.' }
    }
    const additive = !isTime(x) && !NOT_ADDITIVE_UNITS.has(y.unit ?? '') && !NOT_ADDITIVE_NAMES.test(y.name)
    if (!additive || values.some((value) => value === null || value < 0) || values.every((v) => v === 0)) {
      return { problem: 'Ces valeurs ne sont pas les parts d’un total : choisissez des barres.' }
    }
    if (categories.length > MAX_SLICES) {
      return { problem: `Plus de ${String(MAX_SLICES)} parts : des barres seront plus lisibles.` }
    }
  }
  return { plot: { x, y, categories, series } }
}

/** Phrase lue par les lecteurs d'écran (NF15) ; le détail est dans le tableau. */
export function describe(plot: Plot, type: ChartType): string {
  const kind = { bar: 'Barres', line: 'Courbe', pie: 'Secteurs', kpi: 'Indicateur', table: 'Tableau' }[type]
  const several = plot.series.length > 1 ? `, ${String(plot.series.length)} séries` : ''
  return `${kind} : ${header(plot.y)} par ${label(plot.x.name).toLowerCase()}, ${String(plot.categories.length)} valeurs${several}. Les données sont dans le tableau.`
}

/** Hauteur utile : des barres horizontales demandent une ligne par catégorie. */
export function chartHeight(plot: Plot, type: ChartType, narrow = false, available?: number): number {
  return type === 'bar' && isHorizontal(plot, narrow)
    ? Math.max(available ?? 220, plot.categories.length * Math.max(narrow ? 40 : 28, plot.series.length * 16) + 90)
    : (available ?? 320)
}

function isHorizontal(plot: Plot, narrow: boolean): boolean {
  return (
    plot.categories.length > HORIZONTAL_FROM ||
    plot.categories.some((name) => name.length > 18) ||
    plot.categories.join('').length > (narrow ? MAX_AXIS_CHARACTERS / 3 : MAX_AXIS_CHARACTERS)
  )
}

const compact = new Intl.NumberFormat('fr-FR', { notation: 'compact', maximumFractionDigits: 1 })

export function chartOption(plot: Plot, type: ChartType, theme: Theme, narrow = false): EChartsCoreOption {
  const colors = THEMES[theme]
  const text = { color: colors.muted, fontFamily: FONT, fontSize: 12 }
  const show = (value: unknown) => withUnit(typeof value === 'number' ? value : null, plot.y)
  const many = plot.series.length > 1
  const base = {
    color: [...colors.series],
    animationDuration: 250,
    textStyle: { fontFamily: FONT, color: colors.ink },
    legend: { show: many || type === 'pie', bottom: 0, type: 'scroll', textStyle: text, icon: 'roundRect' },
    tooltip: {
      trigger: type === 'pie' ? 'item' : 'axis',
      axisPointer: { type: type === 'line' ? 'line' : 'shadow' },
      valueFormatter: show,
      renderMode: 'richText', // aucun HTML construit à partir des données
      backgroundColor: colors.surface,
      borderColor: colors.grid,
      textStyle: { color: colors.ink },
    },
  }
  if (type === 'pie') {
    return {
      ...base,
      series: [
        {
          type: 'pie',
          radius: ['45%', '70%'],
          center: ['50%', '44%'],
          itemStyle: { borderColor: colors.surface, borderWidth: 2 },
          label: { ...text, formatter: '{b} : {d} %' },
          data: plot.categories.map((name, index) => ({ name, value: plot.series[0]?.values[index] ?? 0 })),
        },
      ],
    }
  }
  const horizontal = type === 'bar' && isHorizontal(plot, narrow)
  const categoryAxis = {
    type: 'category',
    data: plot.categories,
    inverse: horizontal,
    axisTick: { show: false },
    axisLine: { lineStyle: { color: colors.grid } },
    axisLabel: {
      ...text,
      width: horizontal ? (narrow ? 100 : 180) : undefined,
      overflow: narrow ? 'break' : 'truncate',
      interval: type === 'bar' ? 0 : 'auto', // une barre n'est jamais sans nom
    },
  }
  const valueAxis = {
    type: 'value',
    name: header(plot.y),
    nameLocation: horizontal ? 'middle' : 'end',
    nameGap: horizontal ? 28 : 12,
    nameTextStyle: { ...text, align: horizontal ? 'center' : 'left' },
    scale: type === 'line', // des barres partent toujours de zéro
    splitNumber: horizontal && narrow ? 3 : 5,
    axisLabel: { ...text, formatter: (value: number) => compact.format(value) },
    splitLine: { lineStyle: { color: colors.grid } },
  }
  const labelled = !many && plot.categories.length <= MAX_LABELLED
  return {
    ...base,
    grid: { left: 8, right: horizontal ? 64 : 24, top: 36, bottom: (many ? 36 : 8) + (horizontal ? 24 : 0), containLabel: true },
    xAxis: horizontal ? valueAxis : categoryAxis,
    yAxis: horizontal ? categoryAxis : valueAxis,
    series: plot.series.map((series) =>
      type === 'line'
        ? {
            type: 'line',
            name: series.name,
            data: series.values,
            lineStyle: { width: 2 },
            symbol: 'circle',
            symbolSize: 8,
            itemStyle: { borderColor: colors.surface, borderWidth: 2 },
            connectNulls: false, // une campagne sans donnée reste un trou
          }
        : {
            type: 'bar',
            name: series.name,
            data: series.values,
            barMaxWidth: 24,
            barGap: '10%',
            itemStyle: { borderRadius: horizontal ? [0, 4, 4, 0] : [4, 4, 0, 0] },
            label: {
              show: labelled,
              position: horizontal ? 'right' : 'top',
              color: colors.ink,
              formatter: ({ value }: { value: unknown }) =>
                typeof value === 'number' ? formatValue(value, plot.y) : '',
            },
          },
    ),
  }
}
