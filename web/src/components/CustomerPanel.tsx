import { useEffect } from 'react'
import { X, Mail, Phone, Building2, Calendar, TrendingUp } from 'lucide-react'
import { useFetch } from '../hooks/useFetch'
import { api } from '../lib/api'
import { formatDateTime, formatExactCentsWithCommas } from '../lib/format'

interface CustomerPanelProps {
  customerId: string
  onClose: () => void
}

function customerFullName(
  givenName: string | null,
  familyName: string | null,
): string {
  const parts = [givenName, familyName].filter(Boolean)
  return parts.length > 0 ? parts.join(' ') : 'Unknown Customer'
}

function orderStateLabel(state: string | null): string {
  if (!state) return '—'
  return state.charAt(0).toUpperCase() + state.slice(1).toLowerCase()
}

export function CustomerPanel({ customerId, onClose }: CustomerPanelProps) {
  const { data, loading } = useFetch(
    () => api.getCustomerDetail(customerId),
    [customerId],
  )

  // Close on Escape key
  useEffect(() => {
    function handleKey(e: KeyboardEvent) {
      if (e.key === 'Escape') onClose()
    }
    document.addEventListener('keydown', handleKey)
    return () => document.removeEventListener('keydown', handleKey)
  }, [onClose])

  return (
    <aside className="customer-panel">
      <div className="panel-header">
        <div className="panel-title">
          {loading ? (
            <span className="panel-name-skeleton" />
          ) : (
            <span className="panel-name">
              {customerFullName(data?.given_name ?? null, data?.family_name ?? null)}
            </span>
          )}
          {data && (
            <span className={`status-badge ${data.is_active ? 'badge-active' : 'badge-inactive'}`}>
              {data.is_active ? 'Active' : 'Inactive'}
            </span>
          )}
        </div>
        <button type="button" className="panel-close" onClick={onClose} aria-label="Close panel">
          <X size={16} />
        </button>
      </div>

      {loading && (
        <div className="panel-body">
          {[1, 2, 3, 4].map((i) => (
            <div key={i} className="panel-skeleton-row" />
          ))}
        </div>
      )}

      {!loading && data && (
        <div className="panel-body">
          {/* Contact info */}
          <div className="panel-section">
            {data.email_address && (
              <div className="panel-row">
                <Mail size={13} className="panel-row-icon" />
                <span>{data.email_address}</span>
              </div>
            )}
            {data.phone_number && (
              <div className="panel-row">
                <Phone size={13} className="panel-row-icon" />
                <span>{data.phone_number}</span>
              </div>
            )}
            {data.company_name && (
              <div className="panel-row">
                <Building2 size={13} className="panel-row-icon" />
                <span>{data.company_name}</span>
              </div>
            )}
            {data.local_created_at && (
              <div className="panel-row">
                <Calendar size={13} className="panel-row-icon" />
                <span>Member since {formatDateTime(data.local_created_at)}</span>
              </div>
            )}
          </div>

          {/* Total spend */}
          <div className="panel-section panel-spend-section">
            <div className="panel-spend-row">
              <div className="panel-spend-label">
                <TrendingUp size={13} className="panel-row-icon" />
                Total Spend
              </div>
              <span className="panel-spend-value">
                {formatExactCentsWithCommas(data.total_spend_cents)}
              </span>
            </div>
          </div>

          {/* Order history */}
          <div className="panel-section">
            <p className="panel-section-title">
              Order History
              {data.orders.length > 0 && (
                <span className="panel-section-count"> (last {data.orders.length})</span>
              )}
            </p>
            {data.orders.length === 0 ? (
              <p className="panel-empty">No orders found.</p>
            ) : (
              <div className="panel-orders">
                {data.orders.map((order) => (
                  <div key={order.id} className="panel-order-row">
                    <div className="panel-order-meta">
                      <span className="panel-order-date">
                        {order.created_at ? formatDateTime(order.created_at) : '—'}
                      </span>
                      <span className="panel-order-items">
                        {order.item_count} {order.item_count === 1 ? 'item' : 'items'}
                      </span>
                    </div>
                    <div className="panel-order-right">
                      <span className="panel-order-total tabular-nums">
                        {formatExactCentsWithCommas(order.total_money_cents)}
                      </span>
                      <span className="panel-order-state">
                        {orderStateLabel(order.state)}
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      )}
    </aside>
  )
}
