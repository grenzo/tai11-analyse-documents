import { useRef, useState, type ReactNode } from 'react'

/**
 * Avis qui prend le focus quand un formulaire ou un élément de liste disparaît : l'action est
 * annoncée, et le clavier reste dans la section (NF15).
 */
export function useNotice(): [ReactNode, (text: string) => void] {
  const line = useRef<HTMLParagraphElement>(null)
  const [text, setText] = useState('')
  const notice = (
    <p ref={line} role="status" tabIndex={-1} className="notice">
      {text}
    </p>
  )
  return [
    notice,
    (next) => {
      setText(next)
      line.current?.focus()
    },
  ]
}
