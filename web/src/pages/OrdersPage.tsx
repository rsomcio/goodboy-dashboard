import { useState } from 'react'
import { Topbar } from '../components/Topbar'
import { DateRangeFilter, type DateRange } from '../components/DateRangeFilter'
import { DeviceFilter, type DeviceValue } from '../components/DeviceFilter'
import { TotalsBox } from '../components/TotalsBox'
import { OrderTopItemsCard } from '../components/OrderTopItemsCard'
import { Pagination } from '../components/Pagination'
import { useFetch } from '../hooks/useFetch'
import { api } from '../lib/api'
import { formatCardExpiry, formatDateTime, formatExactCents } from '../lib/format'

const PAGE_SIZE_OPTIONS = [25, 50, 100, 200]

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

function customerName(givenName: string | null, familyName: string | null): string {
  const parts = [givenName, familyName].filter(Boolean)
  return parts.length > 0 ? parts.join(' ') : '—'
}

export function OrdersPage() {
  const [range, setRange] = useState<DateRange>(defaultRange())
  const [device, setDevice] = useState<DeviceValue>('all')
  const [pageSize, setPageSize] = useState(50)
  const [page, setPage] = useState(1)

  const deviceParam = device === 'all' ? undefined : device

  const { data, loading, error } = useFetch(
    () =>
      api.getOrderDetails({
        startDate: range.startDate,
        endDate: range.endDate,
        device: deviceParam,
        limit: pageSize,
        offset: (page - 1) * pageSize,
      }),
    [range, device, pageSize, page],
  )

  const { data: totals, loading: totalsLoading } = useFetch(
    () =>
      api.getOrderTotals({
        startDate: range.startDate,
        endDate: range.endDate,
        device: deviceParam,
      }),
    [range, device],
  )

  function handleRangeChange(next: DateRange) {
    setRange(next)
    setPage(1)
  }

  function handleDeviceChange(next: DeviceValue) {
    setDevice(next)
    setPage(1)
  }

  function handlePageSizeChange(size: number) {
    setPageSize(size)
    setPage(1)
  }

  const total = data?.total ?? 0
  const pageCount = Math.max(Math.ceil(total / pageSize), 1)

  const filterParams = {
    startDate: range.startDate,
    endDate: range.endDate,
    device: deviceParam,
  }

  return (
    <>
      <Topbar title="Orders">
        <DateRangeFilter value={range} onChange={handleRangeChange} />
        <DeviceFilter value={device} onChange={handleDeviceChange} />
        <div className="topbar-spacer" />
        <label className="page-size-select">
          Rows per page
          <select
            value={pageSize}
            onChange={(e) => handlePageSizeChange(Number(e.target.value))}
          >
            {PAGE_SIZE_OPTIONS.map((size) => (
              <option key={size} value={size}>
                {size}
              </option>
            ))}
          </select>
        </label>
      </Topbar>

      <div className="orders-summary-grid">
        <TotalsBox
          totalSumCents={totals?.total_sum_cents ?? null}
          totalOrders={totals?.total_orders ?? null}
          avgOrderValueCents={totals?.avg_order_value_cents ?? null}
          totalCustomers={totals?.total_customers ?? null}
          loading={totalsLoading}
        />
        <OrderTopItemsCard filters={filterParams} />
      </div>

      <div className="card table-card">
        <div className="table-scroll">
          <table className="data-table">
            <thead>
              <tr>
                <th>Date</th>
                <th>Item</th>
                <th className="col-num">Qty</th>
                <th className="col-num">Price</th>
                <th>Customer</th>
                <th>Email</th>
                <th>Phone</th>
                <th>Card</th>
                <th>Expires</th>
                <th>Device</th>
              </tr>
            </thead>
            <tbody>
              {loading && (
                <tr>
                  <td colSpan={10} className="table-empty">
                    Loading…
                  </td>
                </tr>
              )}
              {!loading && error && (
                <tr>
                  <td colSpan={10} className="table-empty">
                    Failed to load orders.
                  </td>
                </tr>
              )}
              {!loading && !error && data?.items.length === 0 && (
                <tr>
                  <td colSpan={10} className="table-empty">
                    No orders in this date range.
                  </td>
                </tr>
              )}
              {!loading &&
                !error &&
                data?.items.map((row, i) => (
                  <tr key={i}>
                    <td>{formatDateTime(row.date)}</td>
                    <td>{row.item_name ?? '—'}</td>
                    <td className="col-num tabular-nums">{row.quantity ?? '—'}</td>
                    <td className="col-num tabular-nums">{formatExactCents(row.price_cents)}</td>
                    <td>{customerName(row.given_name, row.family_name)}</td>
                    <td>{row.email_address ?? '—'}</td>
                    <td>{row.phone_number ?? '—'}</td>
                    <td>
                      {row.card_brand ? `${row.card_brand} •••• ${row.card_last_4}` : '—'}
                    </td>
                    <td className="tabular-nums">
                      {formatCardExpiry(row.card_exp_month, row.card_exp_year)}
                    </td>
                    <td>{row.device_name ?? '—'}</td>
                  </tr>
                ))}
            </tbody>
          </table>
        </div>

        <Pagination
          page={page}
          pageCount={pageCount}
          total={total}
          pageSize={pageSize}
          onPageChange={setPage}
        />
      </div>
    </>
  )
}
