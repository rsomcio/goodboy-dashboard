export interface DashboardStats {
  total_revenue_cents: number
  revenue_change_pct: number | null
  total_orders: number
  orders_change_pct: number | null
  avg_order_value_cents: number
  aov_change_pct: number | null
  total_customers: number
  new_customers_this_week: number
  failed_payments: number
  failed_payments_change_pct: number | null
}

export interface RevenueTrendPoint {
  date: string
  revenue_cents: number
}

export interface RecentOrder {
  id: string
  ticket_name: string | null
  item_count: number
  total_money_cents: number | null
  created_at: string | null
}

export interface TopItem {
  name: string
  quantity_sold: number
  revenue_cents: number
}

export interface RecentPayment {
  id: string
  status: string | null
  amount_cents: number | null
  card_brand: string | null
  card_last_4: string | null
  source_type: string | null
  created_at: string | null
}

export interface OrderDetailRow {
  date: string | null
  item_name: string | null
  quantity: number | null
  price_cents: number | null
  card_brand: string | null
  card_last_4: string | null
  card_exp_month: number | null
  card_exp_year: number | null
  device_name: string | null
  given_name: string | null
  family_name: string | null
  email_address: string | null
  phone_number: string | null
}

export interface OrderDetailListResponse {
  items: OrderDetailRow[]
  total: number
  limit: number
  offset: number
}

export interface OrderTotals {
  total_orders: number
  total_sum_cents: number
  avg_order_value_cents: number
  total_customers: number
}

export interface OrderDetailsParams {
  startDate?: string
  endDate?: string
  device?: string
  limit: number
  offset: number
}

export interface OrderTotalsParams {
  startDate?: string
  endDate?: string
  device?: string
}

export interface CustomerRow {
  id: string
  given_name: string | null
  family_name: string | null
  email_address: string | null
  phone_number: string | null
  company_name: string | null
  local_created_at: string | null
  is_active: boolean | null
}

export interface CustomerListResponse {
  items: CustomerRow[]
  total: number
  limit: number
  offset: number
}

export interface CustomerOrderRow {
  id: string
  created_at: string | null
  total_money_cents: number | null
  state: string | null
  item_count: number
}

export interface CustomerDetail extends CustomerRow {
  orders: CustomerOrderRow[]
  total_spend_cents: number
}

export interface CustomersParams {
  search?: string
  limit: number
  offset: number
}

export interface DashboardFilterParams {
  startDate?: string
  endDate?: string
  device?: string
}

async function fetchJson<T>(path: string): Promise<T> {
  const res = await fetch(`/api${path}`)
  if (!res.ok) {
    throw new Error(`Request to ${path} failed with status ${res.status}`)
  }
  return res.json() as Promise<T>
}

export const api = {
  getDashboardStats: ({ startDate, endDate, device }: DashboardFilterParams = {}) => {
    const params = new URLSearchParams()
    if (startDate) params.set('start_date', startDate)
    if (endDate) params.set('end_date', endDate)
    if (device) params.set('device', device)
    const query = params.toString()
    return fetchJson<DashboardStats>(`/dashboard/stats${query ? `?${query}` : ''}`)
  },
  getRevenueTrend: ({ days = 30, startDate, endDate, device }: DashboardFilterParams & { days?: number } = {}) => {
    const params = new URLSearchParams({ days: String(days) })
    if (startDate) params.set('start_date', startDate)
    if (endDate) params.set('end_date', endDate)
    if (device) params.set('device', device)
    return fetchJson<RevenueTrendPoint[]>(`/dashboard/revenue-trend?${params.toString()}`)
  },
  getRecentOrders: (limit = 10) =>
    fetchJson<RecentOrder[]>(`/dashboard/recent-orders?limit=${limit}`),
  getTopItems: ({ limit = 5, startDate, endDate, device }: DashboardFilterParams & { limit?: number } = {}) => {
    const params = new URLSearchParams({ limit: String(limit) })
    if (startDate) params.set('start_date', startDate)
    if (endDate) params.set('end_date', endDate)
    if (device) params.set('device', device)
    return fetchJson<TopItem[]>(`/dashboard/top-items?${params.toString()}`)
  },
  getRecentPayments: (limit = 10) =>
    fetchJson<RecentPayment[]>(`/dashboard/recent-payments?limit=${limit}`),
  getOrderDetails: ({ startDate, endDate, device, limit, offset }: OrderDetailsParams) => {
    const params = new URLSearchParams({ limit: String(limit), offset: String(offset) })
    if (startDate) params.set('start_date', startDate)
    if (endDate) params.set('end_date', endDate)
    if (device) params.set('device', device)
    return fetchJson<OrderDetailListResponse>(`/orders/details?${params.toString()}`)
  },
  getOrderTotals: ({ startDate, endDate, device }: OrderTotalsParams) => {
    const params = new URLSearchParams()
    if (startDate) params.set('start_date', startDate)
    if (endDate) params.set('end_date', endDate)
    if (device) params.set('device', device)
    const query = params.toString()
    return fetchJson<OrderTotals>(`/orders/totals${query ? `?${query}` : ''}`)
  },
  getOrderTopItems: ({ startDate, endDate, device }: OrderTotalsParams, limit = 5) => {
    const params = new URLSearchParams({ limit: String(limit) })
    if (startDate) params.set('start_date', startDate)
    if (endDate) params.set('end_date', endDate)
    if (device) params.set('device', device)
    return fetchJson<TopItem[]>(`/orders/top-items?${params.toString()}`)
  },
  getCustomers: ({ search, limit, offset }: CustomersParams) => {
    const params = new URLSearchParams({ limit: String(limit), offset: String(offset) })
    if (search) params.set('search', search)
    return fetchJson<CustomerListResponse>(`/customers?${params.toString()}`)
  },
  getCustomerDetail: (id: string) => fetchJson<CustomerDetail>(`/customers/${id}`),
}
