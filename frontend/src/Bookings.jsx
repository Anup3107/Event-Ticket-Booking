import { useEffect, useState } from 'react'
import { api, money, when } from './api'
import { canCancel } from './rules'

export default function Bookings() {
  const [bookings, setBookings] = useState(null)
  const [error, setError] = useState('')
  const load = () => api('/bookings/me').then(setBookings).catch(e => setError(e.message))
  useEffect(() => { load() }, [])
  const cancel = id => api(`/bookings/${id}/cancel`, { method: 'POST' }).then(load).catch(e => setError(e.message))

  return (
    <>
      {error && <p role="alert" className="text-red-700">{error}</p>}
      {bookings?.length === 0 && <p>No bookings yet. Pick an event to book your first ticket.</p>}
      <ul className="grid gap-3">
        {bookings?.map(b => (
          <li key={b.id} className="flex flex-wrap items-center justify-between gap-2 rounded-lg bg-white p-4">
            <div>
              <h3 className="text-xl">{b.event.name}</h3>
              <p>{when(b.event.starts_at)}. {b.tickets} {b.tickets === 1 ? 'ticket' : 'tickets'}, {money(b.total_paise)}, {b.status}.</p>
              <p className="text-sm">Booked {when(b.booked_at)}</p>
            </div>
            {canCancel(b) && <button onClick={() => cancel(b.id)}>Cancel booking</button>}
          </li>
        ))}
      </ul>
    </>
  )
}
