import { expect, test } from 'vitest'
import { canBook, canCancel } from './rules'

const now = new Date('2030-01-01T00:00:00Z')
const future = { starts_at: '2030-02-01T00:00:00Z', seats: 2 }
const past = { starts_at: '2029-01-01T00:00:00Z', seats: 2 }

test('book only upcoming events with seats', () => {
  expect(canBook(future, now)).toBe(true)
  expect(canBook({ ...future, seats: 0 }, now)).toBe(false)
  expect(canBook(past, now)).toBe(false)
})

test('cancel only confirmed bookings before the start', () => {
  expect(canCancel({ status: 'confirmed', event: future }, now)).toBe(true)
  expect(canCancel({ status: 'cancelled', event: future }, now)).toBe(false)
  expect(canCancel({ status: 'confirmed', event: past }, now)).toBe(false)
})

test('no cancel when the event was deleted', () => {
  expect(canCancel({ status: 'confirmed', event: { ...future, deleted: true } }, now)).toBe(false)
})
