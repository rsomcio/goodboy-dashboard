import { CreditCard, Banknote } from 'lucide-react'
import { useFetch } from '../hooks/useFetch'
import { api } from '../lib/api'
import { formatCents, formatRelativeTime } from '../lib/format'

function statusLabel(status: string | null): string {
  if (!status) return 'Unknown'
  return status.charAt(0) + status.slice(1).toLowerCase()
}

export function RecentPaymentsCard() {
  const { data: payments, loading } = useFetch(() => api.getRecentPayments(6), [])

  return (
    <div className="card list-card">
      <h3>Recent Transactions</h3>
      <div className="list-items">
        {loading && <p className="stat-label">Loading…</p>}
        {!loading && payments?.length === 0 && <p className="stat-label">No transactions yet</p>}
        {payments?.map((payment) => {
          const isCard = payment.source_type === 'CARD'
          return (
            <div className="list-item" key={payment.id}>
              <span className="list-icon">
                {isCard ? <CreditCard size={15} /> : <Banknote size={15} />}
              </span>
              <div className="list-item-body">
                <p className="list-item-title">
                  {isCard && payment.card_brand
                    ? `${payment.card_brand} •••• ${payment.card_last_4}`
                    : 'Cash'}
                </p>
                <p className="list-item-desc">
                  {statusLabel(payment.status)} · {formatRelativeTime(payment.created_at)}
                </p>
              </div>
              <span className="list-item-amount tabular-nums">
                {formatCents(payment.amount_cents)}
              </span>
            </div>
          )
        })}
      </div>
    </div>
  )
}
