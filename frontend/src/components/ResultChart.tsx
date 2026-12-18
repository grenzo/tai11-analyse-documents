import { lazy, Suspense, useId, useMemo, useState } from 'react'
import type { ChartSuggestion, Result } from '../api/client'
import {
  availableTypes,
  CHART_LABELS,
  chartHeight,
  chartOption,
  describe,
  initialSpec,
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

function Plot({ result, spec }: { result: Result; spec: ChartSpec }) {
  const theme = useTheme()
  const narrow = useNarrow()
  const drawing = useMemo(() => {
    const prepared = prepare(result, spec)
    return 'problem' in prepared
      ? prepared
      : {
          option: chartOption(prepared.plot, spec.type, theme, narrow),
          height: chartHeight(prepared.plot, spec.type, narrow),
          description: describe(prepared.plot, spec.type),
        }
  }, [result, spec, theme, narrow])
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

/** Graphique suggéré par le moteur, que l'utilisateur peut changer (F24). */
export function ResultChart({ result, suggestion }: { result: Result; suggestion: ChartSuggestion | null }) {
  const [spec, setSpec] = useState(() => initialSpec(result, suggestion))
  const types = availableTypes(result)
  if (types.length === 1) {
    return null
  }
  const named = (names: string[]): [string, string][] => names.map((name) => [name, label(name)])
  const drawn = spec.type !== 'kpi' && spec.type !== 'table'
  return (
    <div className="result-chart">
      <div className="toolbar" role="group" aria-label="Réglages du graphique">
        <Choice
          name="Affichage"
          value={spec.type}
          options={types.map((type) => [type, CHART_LABELS[type]])}
          onChange={(value) => {
            const type = types.find((known) => known === value)
            if (type) {
              setSpec(withType(result, spec, type))
            }
          }}
        />
        {(drawn || spec.type === 'kpi') && measures(result).length > 1 && (
          <Choice
            name="Valeurs"
            value={spec.y ?? ''}
            options={named(measures(result).map((column) => column.name))}
            onChange={(y) => {
              setSpec(withColumn(spec, 'y', y))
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
                setSpec(withColumn(spec, 'x', x))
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
                setSpec(withColumn(spec, 'series', series || null))
              }}
            />
          </>
        )}
      </div>
      {spec.type === 'kpi' && <Kpi result={result} spec={spec} />}
      {drawn && <Plot result={result} spec={spec} />}
    </div>
  )
}
