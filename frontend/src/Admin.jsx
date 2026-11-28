import { useEffect, useState } from 'react'
import { Logo } from './components.jsx'

// Officer view for the demo: see submitted applications and approve / send back with a reason.
export default function Admin() {
  const token = new URLSearchParams(window.location.search).get('token') || ''
  const q = token ? `?token=${encodeURIComponent(token)}` : ''
  const [rows, setRows] = useState(null)
  const [err, setErr] = useState('')
  const [reason, setReason] = useState({})

  const load = () => fetch(`/api/admin/applications${q}`).then(async (r) => {
    if (!r.ok) throw new Error(r.status === 401 ? 'Admin token required: open /admin?token=…' : 'Could not load')
    setRows(await r.json())
  }).catch((e) => setErr(e.message))

  useEffect(() => { load(); const i = setInterval(load, 5000); return () => clearInterval(i) }, []) // eslint-disable-line

  const setStatus = async (id, status) => {
    await fetch(`/api/admin/applications/${id}/status${q}`, {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ status, reason: status === 'rejected' ? (reason[id] || 'IFSC code does not match the bank branch. Please check your passbook.') : null }),
    })
    load()
  }

  return (
    <div className="admin">
      <header className="top"><Logo small /><h1>Officer view</h1></header>
      {err && <p className="warn">{err}</p>}
      {!rows && !err && <div className="spinner" />}
      {rows && rows.length === 0 && <p className="empty">No applications yet. Submit one from the home page.</p>}
      {rows && rows.map((a) => (
        <article key={a.id} className="app-row">
          <div className="app-meta">
            <b>{a.id}</b>
            <span className={`status-pill ${a.status}`}>{a.status}</span>
            <span>{new Date(a.created * 1000).toLocaleString()}</span>
            <span>Lang: {a.lang}</span>
            <span>Docs: {a.docs.length}/3</span>
            <a href={`/api/applications/${a.id}/pdf`} target="_blank" rel="noreferrer">PDF</a>
          </div>
          <pre>{JSON.stringify(Object.fromEntries(Object.entries(a.data).map(([k, v]) => [k, v.value_en && v.value_en !== v.value ? `${v.value} (${v.value_en})` : v.value])), null, 2)}</pre>
          <div className="app-actions">
            <button className="primary" onClick={() => setStatus(a.id, 'approved')}>Approve</button>
            <input placeholder="Reason for sending back" value={reason[a.id] || ''} onChange={(e) => setReason({ ...reason, [a.id]: e.target.value })} />
            <button className="secondary" onClick={() => setStatus(a.id, 'rejected')}>Send back</button>
          </div>
        </article>
      ))}
    </div>
  )
}
