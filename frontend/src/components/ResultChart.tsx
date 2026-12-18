import { lazy, Suspense, useId, useMemo } from 'react'
import type { Result } from '../api/client'
import {
  availableTypes,
  CHART_LABELS,
  chartHeight,
  chartOption,
  describe,
  measures,
  prepare,
  withColumn,
  withType,
  type ChartSpec,
} from '../lib/chart'
import { columnLabel, formatValue, label } from '../lib/format'
import { useNarrow, useTheme } from '../lib/useTheme'

const Chart = lazy(() => import('./Chart'))

function Kpi({ result, spec }: { result: Result; spec: ChartSpec }) {
  const index = result.columns.findIndex((column) => column.name === spec.y)
  const column = result.columns[index]
  if (!column) {
    return null
  }
  return (
    <p className="kpi">
      <span className="kpi__value">{formatValue(result.rows[0]?.[index] ?? null, column)}</span>{' '}
      <span className="kpi__label">
        {column.unit ? `${column.unit} · ` : ''}
        {columnLabel(column)}
      </span>
    </p>
  )
}

/** Place disponible dans un widget ; sans elle, le graphique prend sa hauteur habituelle. */
interface Size {
  height: number
  narrow: boolean
}

function Plot({ result, spec, size }: { result: Result; spec: ChartSpec; size: Size | undefined }) {
  const theme = useTheme()
  const smallScreen = useNarrow()
  const narrow = size?.narrow ?? smallScreen
  const available = size?.height
  const drawing = useMemo(() => {
    const prepared = prepare(result, spec)
    return 'problem' in prepared
      ? prepared
      : {
          option: chartOption(prepared.plot, spec.type, theme, narrow),
          height: chartHeight(prepared.plot, spec.type, narrow, available),
          description: describe(prepared.plot, spec.type),
        }
  }, [result, spec, theme, narrow, available])
  if ('problem' in drawing) {
    return <p className="note">{drawing.problem}</p>
  }
  return (
    <Suspense fallback={<div className="chart" style={{ height: drawing.height }} />}>
      <Chart {...drawing} />
    </Suspense>
  )
}

function Choice({
  name,
  value,
  options,
  onChange,
}: {
  name: string
  value: string
  options: [string, string][]
  onChange: (value: string) => void
}) {
  const id = useId()
  return (
    <span className="choice">
      <label htmlFor={id}>{name}</label>
      <select
        id={id}
        value={value}
        onChange={(event) => {
          onChange(event.target.value)
        }}
      >
        {options.map(([key, text]) => (
          <option key={key} value={key}>
            {text}
          </option>
        ))}
      </select>
    </span>
  )
}

/** Graphique d'un résultat (F24) ; sans `onChange`, il est affiché sans ses réglages. */
export function ResultChart({
  result,
  spec,
  onChange,
  size,
}: {
  result: Result
  spec: ChartSpec
  onChange?: ((spec: ChartSpec) => void) | undefined
  size?: Size | undefined
}) {
  const types = availableTypes(result)
  if (types.length === 1) {
    return null
  }
  const named = (names: string[]): [string, string][] => names.map((name) => [name, label(name)])
  const drawn = spec.type !== 'kpi' && spec.type !== 'table'
  return (
    <div className="result-chart">
      {onChange && (
      <div className="toolbar" role="group" aria-label="Réglages du graphique">
        <Choice
          name="Affichage"
          value={spec.type}
          options={types.map((type) => [type, CHART_LABELS[type]])}
          onChange={(value) => {
            const type = types.find((known) => known === value)
            if (type) {
              onChange(withType(result, spec, type))
            }
          }}
        />
        {(drawn || spec.type === 'kpi') && measures(result).length > 1 && (
          <Choice
            name="Valeurs"
            value={spec.y ?? ''}
            options={named(measures(result).map((column) => column.name))}
            onChange={(y) => {
              onChange(withColumn(spec, 'y', y))
            }}
          />
        )}
        {drawn && result.columns.length > 2 && (
          <>
            <Choice
              name="Par"
              value={spec.x ?? ''}
              options={named(result.columns.map((column) => column.name).filter((column) => column !== spec.y))}
              onChange={(x) => {
                onChange(withColumn(spec, 'x', x))
              }}
            />
            <Choice
              name="Séries"
              value={spec.series ?? ''}
              options={[
                ['', 'Aucune'],
                ...named(
                  result.columns.map((column) => column.name).filter((column) => column !== spec.x && column !== spec.y),
                ),
              ]}
              onChange={(series) => {
                onChange(withColumn(spec, 'series', series || null))
              }}
            />
          </>
        )}
      </div>
      )}
      {spec.type === 'kpi' && <Kpi result={result} spec={spec} />}
      {drawn && <Plot result={result} spec={spec} size={size} />}
    </div>
  )
}
