import { useFetch } from '../hooks/useFetch'
import { api, type DashboardFilterParams } from '../lib/api'
import { TopItemsList } from './TopItemsList'

interface TopItemsCardProps {
  filters: DashboardFilterParams
}

export function TopItemsCard({ filters }: TopItemsCardProps) {
  const { data: items, loading } = useFetch(
    () => api.getTopItems({ limit: 5, startDate: filters.startDate, endDate: filters.endDate, device: filters.device }),
    [filters.startDate, filters.endDate, filters.device],
  )

  return (
    <div className="card list-card">
      <h3>Top Selling Items</h3>
      <TopItemsList items={items} loading={loading} />
    </div>
  )
}
