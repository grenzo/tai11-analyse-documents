// Disposition d'un tableau de bord (F34) : grille de 12 colonnes, sans trou vertical.
import type { LayoutItem } from '../api/client'

export const COLUMNS = 12
export const MIN_SIZE = 2
export const MAX_HEIGHT = 24

export type Move = 'left' | 'right' | 'up' | 'down' | 'wider' | 'narrower' | 'taller' | 'shorter'

function sameColumns(a: LayoutItem, b: LayoutItem): boolean {
  return a.x < b.x + b.largeur && b.x < a.x + a.largeur
}

function overlaps(a: LayoutItem, b: LayoutItem): boolean {
  return sameColumns(a, b) && a.y < b.y + b.hauteur && b.y < a.y + a.hauteur
}

/** Remonte chaque widget jusqu'au premier obstacle, comme la grille ; l'ordre reçu est conservé. */
export function compact(items: LayoutItem[]): LayoutItem[] {
  const placed: LayoutItem[] = []
  for (const item of [...items].sort((a, b) => a.y - b.y || a.x - b.x)) {
    const blocked = (y: number) => placed.some((other) => overlaps({ ...item, y }, other))
    let y = item.y
    while (blocked(y)) {
      y += 1
    }
    while (y > 0 && !blocked(y - 1)) {
      y -= 1
    }
    placed.push({ ...item, y })
  }
  return items.map((item) => placed.find((other) => other.id === item.id) ?? item)
}

function clamp(value: number, low: number, high: number): number {
  return Math.min(Math.max(value, low), high)
}

/** Échange un widget avec le plus proche au-dessus qui le fait vraiment monter, ou null. */
function raise(items: LayoutItem[], item: LayoutItem): LayoutItem[] | null {
  const above = items.filter((other) => other.y < item.y && sameColumns(item, other)).sort((a, b) => b.y - a.y)
  for (const other of above) {
    const next = compact(
      items.map((place) => {
        if (place.id === item.id) {
          return { ...place, y: other.y }
        }
        return place.id === other.id ? { ...place, y: other.y + item.hauteur } : place
      }),
    )
    if (next.some((place) => place.id === item.id && place.y < item.y)) {
      return next
    }
  }
  return null
}

/** Déplace ou redimensionne un widget d'un cran : l'équivalent au clavier du glisser-déposer (NF15). */
export function nudge(items: LayoutItem[], id: string, move: Move): LayoutItem[] {
  const item = items.find((other) => other.id === id)
  if (!item) {
    return items
  }
  if (move === 'up') {
    return raise(items, item) ?? items
  }
  if (move === 'down') {
    const below = items.filter((other) => other.y > item.y && sameColumns(item, other)).sort((a, b) => a.y - b.y)
    for (const other of below) {
      const next = raise(items, other)
      if (next?.some((place) => place.id === id && place.y > item.y)) {
        return next
      }
    }
    return items
  }
  const changes = new Map<string, Partial<LayoutItem>>()
  if (move === 'left' || move === 'right') {
    changes.set(id, { x: clamp(item.x + (move === 'left' ? -1 : 1), 0, COLUMNS - item.largeur) })
  } else if (move === 'wider' || move === 'narrower') {
    const largeur = clamp(item.largeur + (move === 'wider' ? 1 : -1), MIN_SIZE, COLUMNS)
    changes.set(id, { largeur, x: Math.min(item.x, COLUMNS - largeur) })
  } else {
    changes.set(id, { hauteur: clamp(item.hauteur + (move === 'taller' ? 1 : -1), MIN_SIZE, MAX_HEIGHT) })
  }
  return compact(items.map((other) => ({ ...other, ...changes.get(other.id) })))
}

export function sameLayout(a: LayoutItem[], b: LayoutItem[]): boolean {
  return a.every((item) => {
    const other = b.find((candidate) => candidate.id === item.id)
    return (
      other?.x === item.x && other.y === item.y && other.largeur === item.largeur && other.hauteur === item.hauteur
    )
  })
}
