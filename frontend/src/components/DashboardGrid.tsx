import type { ReactNode } from 'react'
import { GridLayout, useContainerWidth } from 'react-grid-layout'
import 'react-grid-layout/css/styles.css'
import type { LayoutItem } from '../api/client'
import { COLUMNS, MAX_HEIGHT, MIN_SIZE } from '../lib/layout'
import { useNarrow } from '../lib/useTheme'

const ROW = 48
const GAP = 12
const NARROW_WIDGET = 560

export interface WidgetSize {
  minHeight: number
  narrow: boolean
  /** Sur téléphone, position et taille n'ont pas d'effet visible. */
  stacked: boolean
}

/** Grille à glisser et à redimensionner (F34) ; sur téléphone, une simple colonne en lecture. */
export function DashboardGrid<T extends LayoutItem>({
  items,
  editable,
  onArrange,
  children,
}: {
  items: T[]
  editable: boolean
  onArrange: (items: LayoutItem[]) => void
  children: (item: T, size: WidgetSize) => ReactNode
}) {
  const stacked = useNarrow()
  const { width, containerRef } = useContainerWidth()

  function arrange(layout: readonly { i: string; x: number; y: number; w: number; h: number }[]) {
    onArrange(layout.map((place) => ({ id: place.i, x: place.x, y: place.y, largeur: place.w, hauteur: place.h })))
  }

  function size(item: T): WidgetSize {
    const column = (width - GAP * (COLUMNS - 1)) / COLUMNS
    return { minHeight: 150, stacked, narrow: item.largeur * (column + GAP) < NARROW_WIDGET }
  }

  return (
    <div ref={containerRef}>
      {stacked ? (
        <div className="stack">
          {[...items]
            .sort((a, b) => a.y - b.y || a.x - b.x)
            .map((item) => (
              <div key={item.id}>{children(item, { minHeight: 240, narrow: true, stacked })}</div>
            ))}
        </div>
      ) : (
        <GridLayout
          width={width}
          layout={items.map((item) => ({
            i: item.id,
            x: item.x,
            y: item.y,
            w: item.largeur,
            h: item.hauteur,
            minW: MIN_SIZE,
            minH: MIN_SIZE,
            maxH: MAX_HEIGHT,
          }))}
          gridConfig={{ cols: COLUMNS, rowHeight: ROW, margin: [GAP, GAP], containerPadding: [0, 0] }}
          dragConfig={{ enabled: editable, handle: '.widget__handle' }}
          resizeConfig={{
            enabled: editable,
            // Poignée de souris ; au clavier, la taille se règle dans « Modifier », en français.
            handleComponent: (axis, ref) => (
              <span ref={ref} aria-hidden="true" className={`react-resizable-handle react-resizable-handle-${axis}`} />
            ),
          }}
          onDragStop={arrange}
          onResizeStop={arrange}
        >
          {items.map((item) => (
            <div key={item.id}>{children(item, size(item))}</div>
          ))}
        </GridLayout>
      )}
    </div>
  )
}
