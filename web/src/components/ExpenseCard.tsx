import { useState } from 'react'
import { ArrowUpRight, ArrowDownRight, Info } from 'lucide-react'
import { useFetch } from '../hooks/useFetch'
import { api, type DashboardFilterParams } from '../lib/api'
import { formatCents, formatExactCentsWithCommas, formatPct, formatShortDate, trendFromPct } from '../lib/format'

interface ExpenseCardProps {
  filters: DashboardFilterParams
}

export function ExpenseCard({ filters }: ExpenseCardProps) {
  const [hoveredIndex, setHoveredIndex] = useState<number | null>(null)

  const { data: stats } = useFetch(
    () => api.getDashboardStats(filters),
    [filters.startDate, filters.endDate, filters.device],
  )
  const { data: trend, loading } = useFetch(
    () => api.getRevenueTrend({ startDate: filters.startDate, endDate: filters.endDate, device: filters.device }),
    [filters.startDate, filters.endDate, filters.device],
  )

  const points = trend ?? []
  const maxValue = Math.max(1, ...points.map((d) => d.revenue_cents))

  const historyRows = [
    {
      label: 'Selected Period',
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
          Daily revenue, selected period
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
              points.map((d, i) => (
                <div
                  className="chart-bar-col"
                  key={d.date}
                  onMouseEnter={() => setHoveredIndex(i)}
                  onMouseLeave={() => setHoveredIndex(null)}
                >
                  {hoveredIndex === i && (
                    <div className="chart-tooltip">
                      <span className="chart-tooltip-date">{formatShortDate(d.date)}</span>
                      <span className="chart-tooltip-value">
                        {formatExactCentsWithCommas(d.revenue_cents)}
                      </span>
                    </div>
                  )}
                  <div
                    className={`chart-bar${hoveredIndex === i ? ' chart-bar-hovered' : ''}`}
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
