import { useEffect, useRef, useState } from 'react'
import { api, money, when } from './api'
import { canBook } from './rules'
import EventForm from './EventForm'

function Ticket({ event, isAdmin, act, onEdit }) {
  const [count, setCount] = useState(1)
  const [extra, setExtra] = useState(10)
  return (
    <article className="flex flex-col overflow-hidden rounded-xl bg-white">
      <div className="flex-1 p-4">
        <h3 className="text-2xl">{event.name}</h3>
        <p>{when(event.starts_at)}</p>
        <p>{event.venue}, {event.category} ({event.code})</p>
      </div>
      <div className="relative border-t-2 border-dashed border-ink/40 bg-marigold p-4">
        <span className="absolute -top-3 -left-3 size-6 rounded-full bg-paper" />
        <span className="absolute -top-3 -right-3 size-6 rounded-full bg-paper" />
        <p className="mb-2 font-semibold">{money(event.price_paise)}, {event.seats ? `${event.seats} seats left` : 'sold out'}</p>
        <div className="flex gap-2">
          <input type="number" aria-label="Tickets" min="1" max={event.seats} value={count} onChange={e => setCount(e.target.value)} />
          <button disabled={!canBook(event)}
            onClick={() => act(`/events/${event.id}/book`, 'POST', { tickets: Number(count) }, 'Booked')}>Book</button>
        </div>
        {isAdmin && (
          <div className="mt-2 flex flex-wrap gap-2">
            <input className="!w-20" type="number" aria-label="Seats to add" min="1" value={extra} onChange={e => setExtra(e.target.value)} />
            <button onClick={() => act(`/events/${event.id}/add-seats`, 'POST', { seats: Number(extra) }, 'Seats added')}>Add seats</button>
            <button onClick={() => onEdit(event)}>Edit</button>
            <button onClick={() => confirm(`Delete ${event.name}?`) && act(`/events/${event.id}`, 'DELETE', undefined, 'Deleted')}>Delete</button>
          </div>
        )}
      </div>
    </article>
  )
}

export default function Events({ isAdmin }) {
  const [events, setEvents] = useState([])
  const [filters, setFilters] = useState({})
  const [editing, setEditing] = useState(null)
  const [message, setMessage] = useState('')
  const latest = useRef(0)

  async function load() {
    const query = new URLSearchParams()
    for (const [key, value] of Object.entries(filters)) {
      if (!value) continue
      if (key.endsWith('price')) query.set(key, Math.round(value * 100))
      else if (key === 'date_from') query.set(key, new Date(`${value}T00:00`).toISOString())
      else if (key === 'date_to') query.set(key, new Date(`${value}T23:59:59`).toISOString())
      else query.set(key, value)
    }
    const request = ++latest.current
    try {
      const found = await api(`/events/search?${query}`)
      if (request === latest.current) setEvents(found) // ignore stale replies
    } catch (err) { setMessage(err.message) }
  }
  useEffect(() => { load() }, [filters])

  async function act(path, method, body, done) {
    try {
      await api(path, { method, body })
      setMessage(done); setEditing(null); load()
    } catch (err) { setMessage(err.message) }
  }

  return (
    <>
      <h2 className="mb-2 text-2xl">Search events</h2>
      <div className="mb-4 grid gap-2 sm:grid-cols-4">
        {[['name'], ['venue'], ['category'], ['min_price', 'number'], ['max_price', 'number'], ['date_from', 'date'], ['date_to', 'date']].map(([key, type = 'text']) => (
          <label key={key} className="capitalize">{key.replace('_', ' ')}
            <input type={type} onChange={e => setFilters(f => ({ ...f, [key]: e.target.value }))} />
          </label>
        ))}
        {isAdmin && <button className="self-end" onClick={() => setEditing({})}>Add event</button>}
      </div>
      <p role="status" className="mb-3 font-semibold">{message}</p>
      {editing && <EventForm key={editing.id ?? 'new'} event={editing} onClose={() => setEditing(null)}
        onSave={body => act(editing.id ? `/events/${editing.id}` : '/events', editing.id ? 'PUT' : 'POST', body, 'Event saved')} />}
      {!events.length && <p>No upcoming events match. Try clearing the filters.</p>}
      <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
        {events.map(e => <Ticket key={e.id} event={e} isAdmin={isAdmin} act={act} onEdit={setEditing} />)}
      </div>
    </>
  )
}
