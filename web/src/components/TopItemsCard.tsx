import { useFetch } from '../hooks/useFetch'
import { api } from '../lib/api'
import { TopItemsList } from './TopItemsList'

export function TopItemsCard() {
  const { data: items, loading } = useFetch(() => api.getTopItems(5), [])

  return (
    <div className="card list-card">
      <h3>Top Selling Items</h3>
      <TopItemsList items={items} loading={loading} />
    </div>
  )
}
