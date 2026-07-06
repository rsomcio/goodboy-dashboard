import { ArrowUpRight, ArrowDownRight } from 'lucide-react'

interface StatCardProps {
  label: string
  value: string
  change: string | null
  trend: 'up' | 'down'
  period: string
}

export function StatCard({ label, value, change, trend, period }: StatCardProps) {
  const TrendIcon = trend === 'up' ? ArrowUpRight : ArrowDownRight
  return (
    <div className="card stat-card">
      <p className="stat-label">{label}</p>
      <p className="stat-value tabular-nums">{value}</p>
      <div className="stat-meta">
        {change && (
          <span className={`stat-trend stat-trend-${trend}`}>
            <TrendIcon size={13} />
            {change}
          </span>
        )}
        <span className="stat-period">{period}</span>
      </div>
    </div>
  )
}
