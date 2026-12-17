import { useEffect, useState } from 'react'
import { Activity, Bell, Boxes, LayoutDashboard, Menu, PanelLeftClose, PanelLeftOpen, Radio, ShieldCheck, TableProperties, X } from 'lucide-react'
import { NavLink, Outlet, useLocation } from 'react-router-dom'
import { api } from '../lib/api'
import type { Health } from '../types'
import { useAuth } from '../lib/auth'
import { useNavigate } from 'react-router-dom'

const navItems = [
  { to: '/overview', label: 'Overview', icon: LayoutDashboard },
  { to: '/transactions', label: 'Transactions', icon: TableProperties },
  { to: '/predictions', label: 'Predictions', icon: Activity },
  { to: '/alerts', label: 'Fraud Alerts', icon: Bell },
  { to: '/model', label: 'Model Insights', icon: Boxes },
  { to: '/live', label: 'Live Fraud Intelligence', icon: Radio },
]

const pageTitles: Record<string, string> = {
  '/overview': 'Fraud Intelligence Overview',
  '/transactions': 'Transaction Monitoring',
  '/predictions': 'Prediction History',
  '/alerts': 'Fraud Alerts',
  '/model': 'Model Insights',
}

export function AppShell() {
  const [collapsed, setCollapsed] = useState(false)
  const [mobileOpen, setMobileOpen] = useState(false)
  const [health, setHealth] = useState<Health | null>(null)
  const [healthError, setHealthError] = useState(false)
  const location = useLocation()
  const navigate = useNavigate()
  const { user, logout } = useAuth()

  useEffect(() => {
    let active = true
    const load = async () => {
      try {
        const result = await api.health()
        if (active) {
          setHealth(result)
          setHealthError(false)
        }
      } catch {
        if (active) {
          setHealth(null)
          setHealthError(true)
        }
      }
    }
    void load()
    const interval = window.setInterval(load, 30_000)
    return () => {
      active = false
      window.clearInterval(interval)
    }
  }, [])

  const connected = health?.api_status === 'ok' && health.model_available && health.database_available

  return (
    <div className={`app-shell ${collapsed ? 'sidebar-collapsed' : ''}`}>
      <aside className={`sidebar ${mobileOpen ? 'mobile-open' : ''}`}>
        <div className="brand-row">
          <div className="brand-mark"><ShieldCheck size={20} /></div>
          <div className="brand-copy">
            <strong>FraudSentinel</strong>
            <span>Risk Intelligence</span>
          </div>
          <button className="icon-button mobile-close" onClick={() => setMobileOpen(false)} aria-label="Close navigation">
            <X size={18} />
          </button>
        </div>
        <nav className="side-nav" aria-label="Primary navigation">
          {navItems.map((item) => {
            const Icon = item.icon
            return (
              <NavLink key={item.to} to={item.to} onClick={() => setMobileOpen(false)} className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`} title={collapsed ? item.label : undefined}>
                <Icon size={18} />
                <span>{item.label}</span>
              </NavLink>
            )
          })}
        </nav>
        <div className="sidebar-footer">
          <button className="collapse-button" onClick={() => setCollapsed((value) => !value)}>
            {collapsed ? <PanelLeftOpen size={18} /> : <PanelLeftClose size={18} />}
            <span>{collapsed ? 'Expand' : 'Collapse'}</span>
          </button>
        </div>
      </aside>
      {mobileOpen && <button className="nav-backdrop" aria-label="Close navigation" onClick={() => setMobileOpen(false)} />}

      <main className="main-area">
        <header className="topbar">
          <button className="icon-button menu-button" onClick={() => setMobileOpen(true)} aria-label="Open navigation">
            <Menu size={20} />
          </button>
          <div className="topbar-title">
            <span>FraudSentinel</span>
            <strong>{pageTitles[location.pathname] || 'Dashboard'}</strong>
          </div>
          <div className={`connectivity ${connected ? 'connected' : 'disconnected'}`}>
            <span className="status-dot" />
            {connected ? 'Backend connected' : healthError ? 'Backend unavailable' : 'Checking backend'}
          </div>
          <button className="avatar logout-button" title="Sign out" onClick={() => { logout(); navigate("/login", { replace: true }) }}>{user?.email?.slice(0, 1).toUpperCase() || "FS"}</button>
        </header>
        <div className="page-content">
          <Outlet />
        </div>
      </main>
    </div>
  )
}
