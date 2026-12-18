// Tracé ECharts, chargé à la demande : la page s'affiche sans attendre la bibliothèque.
import { BarChart, LineChart, PieChart } from 'echarts/charts'
import { GridComponent, LegendComponent, TooltipComponent } from 'echarts/components'
import * as echarts from 'echarts/core'
import { SVGRenderer } from 'echarts/renderers'
import { useEffect, useRef } from 'react'

echarts.use([BarChart, LineChart, PieChart, GridComponent, LegendComponent, TooltipComponent, SVGRenderer])

export default function Chart({
  option,
  height,
  description,
  fill = false,
}: {
  option: echarts.EChartsCoreOption
  height: number
  description: string
  /** Remplit la place restante (widget) ; `height` est alors un minimum. */
  fill?: boolean
}) {
  const box = useRef<HTMLDivElement>(null)
  const chart = useRef<echarts.EChartsType | null>(null)

  useEffect(() => {
    if (!box.current) {
      return
    }
    const instance = echarts.init(box.current, null, { renderer: 'svg' })
    chart.current = instance
    const observer = new ResizeObserver(() => {
      instance.resize()
    })
    observer.observe(box.current)
    return () => {
      observer.disconnect()
      instance.dispose()
      chart.current = null
    }
  }, [])

  useEffect(() => {
    chart.current?.setOption(option, { notMerge: true })
    chart.current?.resize()
  }, [option, height])

  return <div ref={box} role="img" aria-label={description} className="chart" style={fill ? { flex: `1 0 ${String(height)}px`, minHeight: height } : { height }} />
}
