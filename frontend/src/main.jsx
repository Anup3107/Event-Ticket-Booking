import { useState } from 'react'
import { createRoot } from 'react-dom/client'
import Auth from './Auth'
import Events from './Events'
import Bookings from './Bookings'
import './index.css'

function App() {
  const [session, setSession] = useState(() => localStorage.getItem('token') && { admin: localStorage.getItem('admin') === 'true' })
  const [page, setPage] = useState('events')
  if (!session) return <Auth onLogin={data => {
    localStorage.setItem('token', data.access_token)
    localStorage.setItem('admin', data.is_admin)
    setSession({ admin: data.is_admin })
  }} />
  return (
    <main className="mx-auto max-w-5xl p-4">
      <header className="mb-6 flex flex-wrap items-center gap-2">
        <h1 className="mr-auto text-4xl">Stubs</h1>
        <button onClick={() => setPage('events')}>Events</button>
        <button onClick={() => setPage('bookings')}>My Bookings</button>
        <button onClick={() => { localStorage.clear(); location.reload() }}>Log out</button>
      </header>
      {page === 'events' ? <Events isAdmin={session.admin} /> : <Bookings />}
    </main>
  )
}

createRoot(document.getElementById('root')).render(<App />)
