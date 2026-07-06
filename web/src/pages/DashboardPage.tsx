import { useState } from 'react'
import { Topbar } from '../components/Topbar'
import { StatGrid } from '../components/StatGrid'
import { ExpenseCard } from '../components/ExpenseCard'
import { RecentOrdersCard } from '../components/RecentOrdersCard'
import { TopItemsCard } from '../components/TopItemsCard'
import { RecentPaymentsCard } from '../components/RecentPaymentsCard'
import { DateRangeFilter, type DateRange } from '../components/DateRangeFilter'
import { DeviceFilter, type DeviceValue } from '../components/DeviceFilter'
import type { DashboardFilterParams } from '../lib/api'

function defaultRange(): DateRange {
  const end = new Date()
  const start = new Date()
  start.setDate(start.getDate() - 30)
  return {
    preset: '30d',
    startDate: `${start.toISOString().slice(0, 10)}T00:00:00Z`,
    endDate: `${end.toISOString().slice(0, 10)}T23:59:59Z`,
  }
}

export function DashboardPage() {
  const [range, setRange] = useState<DateRange>(defaultRange())
  const [device, setDevice] = useState<DeviceValue>('all')

  const filters: DashboardFilterParams = {
    startDate: range.startDate,
    endDate: range.endDate,
    device: device === 'all' ? undefined : device,
  }

  return (
    <>
      <Topbar title="Dashboard">
        <DateRangeFilter value={range} onChange={setRange} />
        <DeviceFilter value={device} onChange={setDevice} />
      </Topbar>

      <StatGrid filters={filters} />

      <section className="mid-grid">
        <ExpenseCard filters={filters} />
      </section>

      <section className="list-grid">
        <RecentOrdersCard />
        <TopItemsCard filters={filters} />
        <RecentPaymentsCard />
      </section>
    </>
  )
}
