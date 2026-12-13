import { useState } from 'react'
import { api } from './api'

export default function Auth({ onLogin }) {
  const [isNew, setNew] = useState(false)
  const [error, setError] = useState('')
  async function submit(e) {
    e.preventDefault()
    const body = Object.fromEntries(new FormData(e.target))
    try {
      if (isNew) await api('/auth/register', { method: 'POST', body })
      onLogin(await api('/auth/login', { method: 'POST', body }))
    } catch (err) { setError(err.message) }
  }
  return (
    <form onSubmit={submit} className="mx-auto mt-24 grid max-w-sm gap-3 p-4">
      <h1 className="text-5xl">Stubs</h1>
      <p>{isNew ? 'Create an account to book tickets.' : 'Log in to book tickets.'}</p>
      <input name="email" type="email" placeholder="Email" required />
      <input name="password" type="password" placeholder="Password (8+ characters)" minLength={8} required />
      {error && <p role="alert" className="text-red-700">{error}</p>}
      <button>{isNew ? 'Register' : 'Log in'}</button>
      <button type="button" className="!bg-transparent !text-ink underline" onClick={() => setNew(!isNew)}>
        {isNew ? 'I already have an account' : 'Create an account'}
      </button>
    </form>
  )
}
