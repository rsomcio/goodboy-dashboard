import { createContext, useContext, useEffect, useState } from 'react'
import { Navigate, Outlet } from 'react-router-dom'
import { Sidebar } from './Sidebar'

interface User {
  id: string
  email: string
  username: string | null
  avatar_url: string | null
}

interface AuthContextValue {
  user: User
}

const AuthContext = createContext<AuthContextValue | null>(null)

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuth must be used inside ProtectedLayout')
  return ctx
}

type AuthState =
  | { status: 'loading' }
  | { status: 'authenticated'; user: User }
  | { status: 'unauthenticated' }

export function ProtectedLayout() {
  const [auth, setAuth] = useState<AuthState>({ status: 'loading' })

  useEffect(() => {
    fetch('/api/auth/me', { credentials: 'include' })
      .then((res) => {
        if (!res.ok) throw new Error('not authenticated')
        return res.json() as Promise<User>
      })
      .then((user) => setAuth({ status: 'authenticated', user }))
      .catch(() => setAuth({ status: 'unauthenticated' }))
  }, [])

  if (auth.status === 'loading') {
    return <div className="auth-loading" aria-label="Loading" />
  }

  if (auth.status === 'unauthenticated') {
    return <Navigate to="/login" replace />
  }

  return (
    <AuthContext.Provider value={{ user: auth.user }}>
      <div className="app-shell">
        <Sidebar user={auth.user} />
        <main className="app-main">
          <Outlet />
        </main>
      </div>
    </AuthContext.Provider>
  )
}
