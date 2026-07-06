import { formatCents } from '../lib/format'

export interface TopItemRow {
  name: string
  quantity_sold: number
  revenue_cents: number
}

interface TopItemsListProps {
  items: TopItemRow[] | null | undefined
  loading: boolean
  emptyMessage?: string
}

const HUES = [205, 25, 150, 265, 45]

export function TopItemsList({
  items,
  loading,
  emptyMessage = 'No items yet',
}: TopItemsListProps) {
  return (
    <div className="list-items">
      {loading && <p className="stat-label">Loading…</p>}
      {!loading && items?.length === 0 && <p className="stat-label">{emptyMessage}</p>}
      {items?.map((item, i) => (
        <div className="list-item" key={item.name}>
          <span
            className="site-thumb"
            style={{
              background: `linear-gradient(135deg, hsl(${HUES[i % HUES.length]} 70% 55%), hsl(${HUES[i % HUES.length]} 70% 35%))`,
            }}
          />
          <div className="list-item-body">
            <p className="list-item-title">{item.name}</p>
            <p className="list-item-desc">{Math.round(item.quantity_sold)} sold</p>
          </div>
          <span className="list-item-amount tabular-nums">{formatCents(item.revenue_cents)}</span>
        </div>
      ))}
    </div>
  )
}
