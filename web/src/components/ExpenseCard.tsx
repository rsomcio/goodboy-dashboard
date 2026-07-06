import { ArrowUpRight, ArrowDownRight, Info } from 'lucide-react'
import { useFetch } from '../hooks/useFetch'
import { api } from '../lib/api'
import { formatCents, formatPct, formatShortDate, trendFromPct } from '../lib/format'

export function ExpenseCard() {
  const { data: stats } = useFetch(() => api.getDashboardStats(), [])
  const { data: trend, loading } = useFetch(() => api.getRevenueTrend(30), [])

  const points = trend ?? []
  const maxValue = Math.max(1, ...points.map((d) => d.revenue_cents))

  const historyRows = [
    {
      label: 'Last 7 Days',
      value: stats ? formatCents(stats.total_revenue_cents) : '—',
      change: stats?.revenue_change_pct != null ? formatPct(stats.revenue_change_pct) : null,
      trend: trendFromPct(stats?.revenue_change_pct ?? null),
    },
  ]

  return (
    <div className="card expense-card">
      <div className="expense-header">
        <h3>Revenue</h3>
        <span className="expense-note">
          <Info size={13} />
          Daily revenue, last 30 days
        </span>
      </div>

      <div className="expense-body">
        <div className="expense-history">
          {historyRows.map((row) => {
            const TrendIcon = row.trend === 'up' ? ArrowUpRight : ArrowDownRight
            return (
              <div className="expense-row" key={row.label}>
                <p className="expense-row-label">{row.label}</p>
                <div className="expense-row-value">
                  <span className="tabular-nums">{row.value}</span>
                  {row.change && (
                    <span className={`stat-trend stat-trend-${row.trend}`}>
                      <TrendIcon size={12} />
                      {row.change}
                    </span>
                  )}
                </div>
              </div>
            )
          })}
        </div>

        <div className="expense-chart">
          <div className="chart-bars">
            {loading && <p className="stat-label">Loading…</p>}
            {!loading &&
              points.map((d) => (
                <div className="chart-bar-col" key={d.date}>
                  <div
                    className="chart-bar"
                    style={{ height: `${(d.revenue_cents / maxValue) * 100}%` }}
                  />
                </div>
              ))}
          </div>
          {!loading && (
            <div className="chart-labels">
              {points.map((d, i) => (
                <span className="chart-bar-label" key={d.date}>
                  {i % 5 === 0 ? formatShortDate(d.date) : ''}
                </span>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
