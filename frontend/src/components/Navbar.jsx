import { useAuth } from '../context/AuthContext'

export default function Navbar({ onMenu }) {
  const { user, logout } = useAuth()
  return (
    <header className="topbar">
      <button className="btn small secondary menu-btn" onClick={onMenu} aria-label="Open menu">☰ Menu</button>
      <span className="muted" style={{ marginLeft: 'auto', marginRight: '1rem' }}>{user?.full_name}</span>
      <button className="btn small secondary" onClick={logout}>Log out</button>
    </header>
  )
}
