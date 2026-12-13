const fields = [['code', 'Event code'], ['name', 'Name'], ['venue', 'Venue'], ['category', 'Category'],
  ['starts_at', 'Date and time', 'datetime-local'], ['price', 'Price (₹)', 'number'], ['seats', 'Seats', 'number']]

const local = iso => {
  const d = new Date(iso)
  return new Date(d - d.getTimezoneOffset() * 60000).toISOString().slice(0, 16)
}

export default function EventForm({ event, onSave, onClose }) {
  const initial = event.id ? { ...event, starts_at: local(event.starts_at), price: event.price_paise / 100 } : {}
  function submit(e) {
    e.preventDefault()
    const { price, seats, starts_at, ...rest } = Object.fromEntries(new FormData(e.target))
    onSave({ ...rest, seats: Number(seats), price_paise: Math.round(price * 100),
      starts_at: new Date(starts_at).toISOString() })
  }
  return (
    <form onSubmit={submit} className="mb-6 grid gap-3 rounded-lg bg-white p-4 sm:grid-cols-2">
      <h2 className="text-2xl sm:col-span-2">{event.id ? 'Edit event' : 'Add event'}</h2>
      {fields.map(([key, label, type = 'text']) => (
        <label key={key}>{label}
          <input name={key} type={type} min="0" step={key === 'price' ? '0.01' : undefined}
            defaultValue={initial[key]} required />
        </label>
      ))}
      <div className="flex gap-2 sm:col-span-2">
        <button>Save event</button><button type="button" onClick={onClose}>Close</button>
      </div>
    </form>
  )
}
