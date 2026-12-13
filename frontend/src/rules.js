const upcoming = (event, now) => new Date(event.starts_at) > now

export const canBook = (event, now = new Date()) => upcoming(event, now) && event.seats > 0

export const canCancel = (booking, now = new Date()) =>
  booking.status === 'confirmed' && !booking.event.deleted && upcoming(booking.event, now)
