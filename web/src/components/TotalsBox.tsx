import { formatExactCents, formatExactCentsWithCommas } from '../lib/format'

interface TotalsBoxProps {
  totalSumCents: number | null
  totalOrders: number | null
  avgOrderValueCents: number | null
  totalCustomers: number | null
  loading: boolean
}

export function TotalsBox({
  totalSumCents,
  totalOrders,
  avgOrderValueCents,
  totalCustomers,
  loading,
}: TotalsBoxProps) {
  return (
    <div className="totals-box">
      <div className="totals-tile">
        <p className="totals-label">Total Sum</p>
        <p className="totals-value tabular-nums">
          {loading || totalSumCents == null ? '—' : formatExactCentsWithCommas(totalSumCents)}
        </p>
      </div>
      <div className="totals-tile">
        <p className="totals-label">Total Orders</p>
        <p className="totals-value tabular-nums">
          {loading || totalOrders == null ? '—' : totalOrders.toLocaleString()}
        </p>
      </div>
      <div className="totals-tile">
        <p className="totals-label">Avg Order Value</p>
        <p className="totals-value tabular-nums">
          {loading || avgOrderValueCents == null ? '—' : formatExactCents(avgOrderValueCents)}
        </p>
      </div>
      <div className="totals-tile">
        <p className="totals-label">Total Customers</p>
        <p className="totals-value tabular-nums">
          {loading || totalCustomers == null ? '—' : totalCustomers.toLocaleString()}
        </p>
      </div>
    </div>
  )
}
