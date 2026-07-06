import { ChevronDown, LayoutGrid } from 'lucide-react'
import { Topbar } from '../components/Topbar'
import { StatGrid } from '../components/StatGrid'
import { ExpenseCard } from '../components/ExpenseCard'
import { RecentOrdersCard } from '../components/RecentOrdersCard'
import { TopItemsCard } from '../components/TopItemsCard'
import { RecentPaymentsCard } from '../components/RecentPaymentsCard'

export function DashboardPage() {
  return (
    <>
      <Topbar title="Dashboard">
        <button type="button" className="filter-chip">
          All Clients
          <ChevronDown size={14} />
        </button>
        <button type="button" className="filter-chip">
          All Categories
          <ChevronDown size={14} />
        </button>
        <div className="topbar-spacer" />
        <button type="button" className="btn-secondary">
          <LayoutGrid size={15} />
          Edit Modules
        </button>
      </Topbar>

      <StatGrid />

      <section className="mid-grid">
        <ExpenseCard />
      </section>

      <section className="list-grid">
        <RecentOrdersCard />
        <TopItemsCard />
        <RecentPaymentsCard />
      </section>
    </>
  )
}
