import { BrowserRouter, Routes, Route, NavLink, useLocation } from 'react-router-dom'
import ExecutiveDashboard  from './pages/ExecutiveDashboard'
import SalesAnalytics      from './pages/SalesAnalytics'
import CustomerAnalytics   from './pages/CustomerAnalytics'
import SupplyChain         from './pages/SupplyChain'
import Inventory           from './pages/Inventory'
import Financial           from './pages/Financial'
import HRAnalytics         from './pages/HRAnalytics'
import RiskIntelligence    from './pages/RiskIntelligence'
import PredictiveCenter    from './pages/PredictiveCenter'
import AIInsights          from './pages/AIInsights'

const NAV = [
  { section: 'Command Center', items: [
    { to: '/',           icon: '⚡', label: 'Executive Dashboard' },
    { to: '/ai-insights',icon: '🤖', label: 'AI Business Insights' },
  ]},
  { section: 'Revenue & Growth', items: [
    { to: '/sales',      icon: '📈', label: 'Sales Analytics' },
    { to: '/customers',  icon: '👥', label: 'Customer Analytics' },
    { to: '/financial',  icon: '💰', label: 'Financial Analytics' },
  ]},
  { section: 'Operations', items: [
    { to: '/supply-chain', icon: '🚢', label: 'Supply Chain' },
    { to: '/inventory',    icon: '📦', label: 'Inventory Analytics' },
  ]},
  { section: 'People & Risk', items: [
    { to: '/hr',         icon: '🧑‍💼', label: 'HR Analytics' },
    { to: '/risk',       icon: '🛡️', label: 'Risk Intelligence' },
  ]},
  { section: 'Intelligence', items: [
    { to: '/predictive', icon: '🔮', label: 'Predictive Center' },
  ]},
]

function Sidebar() {
  return (
    <aside className="sidebar">
      <div className="sidebar-brand">
        <div className="brand-logo">
          <div className="brand-icon">⚡</div>
          <div className="brand-text">
            <span className="brand-name">EBCC</span>
            <span className="brand-sub">Business Command Center</span>
          </div>
        </div>
      </div>
      <nav className="sidebar-nav">
        {NAV.map(group => (
          <div key={group.section}>
            <div className="nav-section-label">{group.section}</div>
            {group.items.map(item => (
              <NavLink key={item.to} to={item.to} end={item.to==='/'} className={({isActive})=>`nav-item${isActive?' active':''}`}>
                <span className="nav-icon">{item.icon}</span>
                {item.label}
              </NavLink>
            ))}
          </div>
        ))}
      </nav>
      <div className="sidebar-footer">
        <div style={{fontWeight:600,marginBottom:4}}>EBCC v1.0.0</div>
        <div>Enterprise Analytics Platform</div>
      </div>
    </aside>
  )
}

function Topbar() {
  const loc = useLocation()
  const flat = NAV.flatMap(g=>g.items)
  const current = flat.find(i=>i.to===loc.pathname) || flat[0]
  const now = new Date().toLocaleString('en-US',{dateStyle:'medium',timeStyle:'short'})
  return (
    <header className="topbar">
      <h1 className="topbar-title">{current.icon} {current.label}</h1>
      <div className="topbar-right">
        <span className="topbar-badge">🌐 Global View</span>
        <span className="topbar-time">{now}</span>
      </div>
    </header>
  )
}

export default function App() {
  return (
    <BrowserRouter>
      <div className="app-layout">
        <Sidebar />
        <div className="main-content">
          <Topbar />
          <main className="page-body">
            <Routes>
              <Route path="/"             element={<ExecutiveDashboard />} />
              <Route path="/sales"        element={<SalesAnalytics />} />
              <Route path="/customers"    element={<CustomerAnalytics />} />
              <Route path="/supply-chain" element={<SupplyChain />} />
              <Route path="/inventory"    element={<Inventory />} />
              <Route path="/financial"    element={<Financial />} />
              <Route path="/hr"           element={<HRAnalytics />} />
              <Route path="/risk"         element={<RiskIntelligence />} />
              <Route path="/predictive"   element={<PredictiveCenter />} />
              <Route path="/ai-insights"  element={<AIInsights />} />
            </Routes>
          </main>
        </div>
      </div>
    </BrowserRouter>
  )
}
