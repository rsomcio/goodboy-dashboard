import { useEffect, useState } from 'react'
import { Search } from 'lucide-react'
import { Topbar } from '../components/Topbar'
import { Pagination } from '../components/Pagination'
import { CustomerPanel } from '../components/CustomerPanel'
import { useFetch } from '../hooks/useFetch'
import { api, type CustomerRow } from '../lib/api'
import { formatDateTime } from '../lib/format'

const PAGE_SIZE_OPTIONS = [25, 50, 100]

function customerName(row: CustomerRow): string {
  const parts = [row.given_name, row.family_name].filter(Boolean)
  return parts.length > 0 ? parts.join(' ') : '—'
}

export function CustomersPage() {
  const [search, setSearch] = useState('')
  const [debouncedSearch, setDebouncedSearch] = useState('')
  const [page, setPage] = useState(1)
  const [pageSize, setPageSize] = useState(50)
  const [selectedId, setSelectedId] = useState<string | null>(null)

  // Debounce search input 300ms
  useEffect(() => {
    const t = setTimeout(() => {
      setDebouncedSearch(search)
      setPage(1)
    }, 300)
    return () => clearTimeout(t)
  }, [search])

  const { data, loading, error } = useFetch(
    () =>
      api.getCustomers({
        search: debouncedSearch || undefined,
        limit: pageSize,
        offset: (page - 1) * pageSize,
      }),
    [debouncedSearch, pageSize, page],
  )

  function handlePageSizeChange(size: number) {
    setPageSize(size)
    setPage(1)
  }

  function handleRowClick(id: string) {
    setSelectedId((prev) => (prev === id ? null : id))
  }

  function handlePanelClose() {
    setSelectedId(null)
  }

  const total = data?.total ?? 0
  const pageCount = Math.max(Math.ceil(total / pageSize), 1)

  return (
    <>
      <Topbar title="Customers">
        <div className="search-wrapper">
          <Search size={14} className="search-icon" />
          <input
            type="search"
            className="search-input"
            placeholder="Search by name or email…"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>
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

      <div className={`customers-layout${selectedId ? ' panel-open' : ''}`}>
        <div className="card table-card customers-table-card">
          <div className="table-scroll">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Name</th>
                  <th>Email</th>
                  <th>Phone</th>
                  <th>Company</th>
                  <th>Member Since</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody>
                {loading && (
                  <tr>
                    <td colSpan={6} className="table-empty">
                      Loading…
                    </td>
                  </tr>
                )}
                {!loading && error && (
                  <tr>
                    <td colSpan={6} className="table-empty">
                      Failed to load customers.
                    </td>
                  </tr>
                )}
                {!loading && !error && data?.items.length === 0 && (
                  <tr>
                    <td colSpan={6} className="table-empty">
                      {debouncedSearch ? 'No customers match your search.' : 'No customers found.'}
                    </td>
                  </tr>
                )}
                {!loading &&
                  !error &&
                  data?.items.map((row) => (
                    <tr
                      key={row.id}
                      className={`table-row-clickable${selectedId === row.id ? ' row-selected' : ''}`}
                      onClick={() => handleRowClick(row.id)}
                    >
                      <td>{customerName(row)}</td>
                      <td>{row.email_address ?? '—'}</td>
                      <td>{row.phone_number ?? '—'}</td>
                      <td>{row.company_name ?? '—'}</td>
                      <td>{row.local_created_at ? formatDateTime(row.local_created_at) : '—'}</td>
                      <td>
                        <span className={`status-badge ${row.is_active ? 'badge-active' : 'badge-inactive'}`}>
                          {row.is_active ? 'Active' : 'Inactive'}
                        </span>
                      </td>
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

        {selectedId && (
          <CustomerPanel customerId={selectedId} onClose={handlePanelClose} />
        )}
      </div>
    </>
  )
}
