import {
  LayoutDashboard,
  ShoppingCart,
  Users2,
  LifeBuoy,
  Settings,
  Users,
  LogOut,
  ChevronsUpDown,
} from 'lucide-react'
import { NavLink } from 'react-router-dom'
import { navItems, navFooterItems } from '../data/dashboard'

const icons: Record<string, React.ComponentType<{ size?: number }>> = {
  LayoutDashboard,
  ShoppingCart,
  Users2,
  LifeBuoy,
  Settings,
  Users,
  LogOut,
}

interface SidebarProps {
  user?: { email: string; username: string | null; avatar_url: string | null }
}

async function handleLogout() {
  await fetch('/api/auth/logout', { method: 'POST', credentials: 'include' })
  window.location.href = '/login'
}

export function Sidebar({ user }: SidebarProps) {
  const avatarInitial = user?.username?.[0]?.toUpperCase()
    ?? user?.email?.[0]?.toUpperCase()
    ?? 'G'
  const displayName = user?.username ?? user?.email ?? 'Account'

  return (
    <aside className="sidebar">
      <button type="button" className="account-switch">
        {user?.avatar_url ? (
          <img
            src={user.avatar_url}
            alt={displayName}
            className="account-avatar account-avatar-img"
          />
        ) : (
          <span className="account-avatar" aria-hidden="true">
            {avatarInitial}
          </span>
        )}
        <span className="account-name">{displayName}</span>
        <ChevronsUpDown size={14} className="account-caret" />
      </button>

      <nav className="nav-group">
        {navItems.map((item) => {
          const Icon = icons[item.icon]
          return (
            <NavLink
              key={item.label}
              to={item.path}
              end
              className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}
            >
              <Icon size={17} />
              <span>{item.label}</span>
            </NavLink>
          )
        })}
      </nav>

      <div className="sidebar-spacer" />

      <nav className="nav-group nav-footer">
        {navFooterItems.filter((i) => i.label !== 'Log Out').map((item) => {
          const Icon = icons[item.icon]
          return (
            <button key={item.label} type="button" className="nav-item">
              <Icon size={17} />
              <span>{item.label}</span>
            </button>
          )
        })}
        <button
          type="button"
          className="nav-item"
          onClick={handleLogout}
        >
          <LogOut size={17} />
          <span>Log Out</span>
        </button>
      </nav>
    </aside>
  )
}
