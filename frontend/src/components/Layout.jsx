import { useState } from 'react'
import { Outlet, Navigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import Navbar from './Navbar'
import Sidebar from './Sidebar'
import Footer from './Footer'
import LoadingSpinner from './LoadingSpinner'

/** Protected shell: redirects to /login when signed out. */
export default function Layout() {
  const { user, loading } = useAuth()
  const [open, setOpen] = useState(false)
  if (loading) return <LoadingSpinner />
  if (!user) return <Navigate to="/login" replace />
  return (
    <div className="app-shell">
      <Sidebar open={open} onNavigate={() => setOpen(false)} />
      <Navbar onMenu={() => setOpen((o) => !o)} />
      <main className="content"><Outlet /></main>
      <Footer />
    </div>
  )
}
