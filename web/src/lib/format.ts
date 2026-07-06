export function formatCents(cents: number | null | undefined): string {
  if (cents == null) return '$0'
  const dollars = cents / 100
  if (Math.abs(dollars) >= 1_000_000) {
    return `$${(dollars / 1_000_000).toFixed(1)}M`
  }
  if (Math.abs(dollars) >= 1_000) {
    return `$${(dollars / 1_000).toFixed(1)}K`
  }
  return `$${dollars.toFixed(2)}`
}

export function formatPct(pct: number | null | undefined): string {
  if (pct == null) return '—'
  return `${Math.abs(pct).toFixed(1)}%`
}

export function trendFromPct(pct: number | null | undefined): 'up' | 'down' {
  return pct != null && pct < 0 ? 'down' : 'up'
}

export function formatRelativeTime(iso: string | null | undefined): string {
  if (!iso) return '—'
  const date = new Date(iso)
  const diffMs = Date.now() - date.getTime()
  const diffMin = Math.round(diffMs / 60_000)
  if (diffMin < 1) return 'Just now'
  if (diffMin < 60) return `${diffMin}m ago`
  const diffHr = Math.round(diffMin / 60)
  if (diffHr < 24) return `${diffHr}h ago`
  const diffDay = Math.round(diffHr / 24)
  if (diffDay < 7) return `${diffDay}d ago`
  return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' })
}

export function formatShortDate(dateStr: string): string {
  const date = new Date(`${dateStr}T00:00:00`)
  return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' })
}

export function formatExactCents(cents: number | null | undefined): string {
  if (cents == null) return 'n/a'
  return `$${(cents / 100).toFixed(2)}`
}

export function formatExactCentsWithCommas(cents: number | null | undefined): string {
  if (cents == null) return 'n/a'
  return `$${(cents / 100).toLocaleString('en-US', {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  })}`
}

export function formatDateTime(iso: string | null | undefined): string {
  if (!iso) return '—'
  const date = new Date(iso)
  return date.toLocaleString('en-US', {
    month: 'short',
    day: 'numeric',
    year: 'numeric',
    hour: 'numeric',
    minute: '2-digit',
  })
}

export function formatCardExpiry(
  month: number | null | undefined,
  year: number | null | undefined,
): string {
  if (!month || !year) return '—'
  return `${String(month).padStart(2, '0')}/${String(year).slice(-2)}`
}

export function formatDateInputValue(date: Date): string {
  return date.toISOString().slice(0, 10)
}
