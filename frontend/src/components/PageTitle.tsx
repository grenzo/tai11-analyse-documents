import { useEffect, useRef } from 'react'

/** Titre de page, qui prend le focus à l'ouverture : le changement est annoncé aux lecteurs d'écran. */
export function PageTitle({ children }: { children: string }) {
  const heading = useRef<HTMLHeadingElement>(null)
  useEffect(() => {
    heading.current?.focus()
  }, [])
  return (
    <h1 ref={heading} tabIndex={-1}>
      {children}
    </h1>
  )
}
