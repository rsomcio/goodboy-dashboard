import { Receipt } from 'lucide-react'
import { useFetch } from '../hooks/useFetch'
import { api } from '../lib/api'
import { formatCents, formatRelativeTime } from '../lib/format'

export function RecentOrdersCard() {
  const { data: orders, loading } = useFetch(() => api.getRecentOrders(6), [])

  return (
    <div className="card list-card">
      <h3>Recent Orders</h3>
      <div className="list-items">
        {loading && <p className="stat-label">Loading…</p>}
        {!loading && orders?.length === 0 && <p className="stat-label">No orders yet</p>}
        {orders?.map((order) => (
          <div className="list-item list-item-detailed" key={order.id}>
            <span className="list-icon">
              <Receipt size={15} />
            </span>
            <div className="list-item-body">
              <div className="list-item-top">
                <p className="list-item-title">
                  {order.ticket_name || `Order #${order.id.slice(-6)}`}
                </p>
                <span className="list-item-date">{formatRelativeTime(order.created_at)}</span>
              </div>
              <p className="list-item-desc">
                {order.item_count} item{order.item_count === 1 ? '' : 's'} ·{' '}
                {formatCents(order.total_money_cents)}
              </p>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
