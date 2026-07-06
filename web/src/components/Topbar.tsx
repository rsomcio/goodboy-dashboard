import type { ReactNode } from 'react'

interface TopbarProps {
  title: string
  children?: ReactNode
}

export function Topbar({ title, children }: TopbarProps) {
  return (
    <header className="topbar">
      <h1>{title}</h1>
      {children && <div className="topbar-controls">{children}</div>}
    </header>
  )
}
