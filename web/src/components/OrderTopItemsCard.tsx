import { useFetch } from '../hooks/useFetch'
import { api } from '../lib/api'
import { TopItemsList } from './TopItemsList'
import type { OrderTotalsParams } from '../lib/api'

interface OrderTopItemsCardProps {
  filters: OrderTotalsParams
}

export function OrderTopItemsCard({ filters }: OrderTopItemsCardProps) {
  const { data: items, loading } = useFetch(
    () => api.getOrderTopItems(filters, 5),
    [filters.startDate, filters.endDate, filters.device],
  )

  return (
    <div className="card list-card">
      <h3>Top Selling Items</h3>
      <TopItemsList items={items} loading={loading} emptyMessage="No items in this range" />
    </div>
  )
}
