import { useFetch } from '../hooks/useFetch'
import { api } from '../lib/api'
import { formatCents, formatPct, trendFromPct } from '../lib/format'
import { StatCard } from './StatCard'

export function StatGrid() {
  const { data: stats, loading, error } = useFetch(() => api.getDashboardStats(), [])

  if (loading) {
    return (
      <section className="stat-grid">
        {Array.from({ length: 5 }).map((_, i) => (
          <div className="card stat-card" key={i}>
            <p className="stat-label">Loading…</p>
          </div>
        ))}
      </section>
    )
  }

  if (error || !stats) {
    return (
      <section className="stat-grid">
        <div className="card stat-card">
          <p className="stat-label">Failed to load stats</p>
        </div>
      </section>
    )
  }

  const cards = [
    {
      label: 'Total Revenue',
      value: formatCents(stats.total_revenue_cents),
      change: stats.revenue_change_pct != null ? formatPct(stats.revenue_change_pct) : null,
      trend: trendFromPct(stats.revenue_change_pct),
      period: 'vs last week',
    },
    {
      label: 'Total Orders',
      value: stats.total_orders.toLocaleString(),
      change: stats.orders_change_pct != null ? formatPct(stats.orders_change_pct) : null,
      trend: trendFromPct(stats.orders_change_pct),
      period: 'vs last week',
    },
    {
      label: 'Avg Order Value',
      value: formatCents(stats.avg_order_value_cents),
      change: stats.aov_change_pct != null ? formatPct(stats.aov_change_pct) : null,
      trend: trendFromPct(stats.aov_change_pct),
      period: 'vs last week',
    },
    {
      label: 'Total Customers',
      value: stats.total_customers.toLocaleString(),
      change: `+${stats.new_customers_this_week}`,
      trend: 'up' as const,
      period: 'new this week',
    },
    {
      label: 'Failed Payments',
      value: stats.failed_payments.toLocaleString(),
      change:
        stats.failed_payments_change_pct != null
          ? formatPct(stats.failed_payments_change_pct)
          : null,
      trend: trendFromPct(stats.failed_payments_change_pct),
      period: 'vs last week',
    },
  ]

  return (
    <section className="stat-grid">
      {cards.map((stat) => (
        <StatCard key={stat.label} {...stat} />
      ))}
    </section>
  )
}
