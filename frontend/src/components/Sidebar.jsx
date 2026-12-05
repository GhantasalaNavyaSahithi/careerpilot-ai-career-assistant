import { NavLink, Link } from 'react-router-dom'

const links = [
  ['/dashboard', 'Dashboard'],
  ['/resume', 'Resume'],
  ['/recommendations', 'Recommended jobs'],
  ['/jobs', 'Job search'],
  ['/assistant', 'AI assistant'],
  ['/profile', 'Profile'],
]

export default function Sidebar({ open, onNavigate }) {
  return (
    <nav className={`sidebar ${open ? 'open' : ''}`} aria-label="Main">
      <Link to="/dashboard" className="brand">🧭 CareerPilot</Link>
      {links.map(([to, label]) => (
        <NavLink key={to} to={to} className="nav-link" onClick={onNavigate}>{label}</NavLink>
      ))}
    </nav>
  )
}
