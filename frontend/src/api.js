export async function api(path, { method = 'GET', body } = {}) {
  const token = localStorage.getItem('token')
  const res = await fetch(`/api${path}`, {
    method,
    headers: { 'Content-Type': 'application/json', ...(token && { Authorization: `Bearer ${token}` }) },
    body: body && JSON.stringify(body),
  })
  const data = res.status === 204 ? null : await res.json().catch(() => null)
  if (res.ok) return data
  if (res.status === 401 && token) { localStorage.clear(); location.reload() }
  const detail = data?.detail
  throw new Error(Array.isArray(detail)
    ? detail.map(d => `${d.loc.at(-1)}: ${d.msg}`).join(', ')
    : detail || 'Request failed. Is the backend running?')
}

export const money = paise => `₹${(paise / 100).toLocaleString('en-IN')}`
export const when = iso => new Date(iso).toLocaleString('en-IN', { dateStyle: 'medium', timeStyle: 'short' })
