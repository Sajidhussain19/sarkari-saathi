import { useEffect, useState } from 'react'
import { Logo } from './components.jsx'

// Department officer view for the demo: see applications, approve or send back with a reason.
export default function Admin() {
  const token = new URLSearchParams(window.location.search).get('token') || ''
  const q = token ? `?token=${encodeURIComponent(token)}` : ''
  const [rows, setRows] = useState(null)
  const [err, setErr] = useState('')
  const [reason, setReason] = useState({})
  const [m, setM] = useState(null)

  const load = () => fetch(`/api/admin/applications${q}`).then(async (r) => {
    if (!r.ok) throw new Error(r.status === 401 ? 'Admin token required: open /admin?token=…' : 'Could not load')
    setRows(await r.json())
    const mr = await fetch(`/api/admin/metrics${q}`)
    if (mr.ok) setM(await mr.json())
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
      {m && <Metrics m={m} />}
      {rows && rows.length === 0 && <p className="empty">No applications yet. Submit one from the home page.</p>}
      {rows && rows.map((a) => (
        <article key={a.id} className="app-row">
          <div className="app-meta">
            <b>{a.id}</b>
            <span className={`status-pill ${a.status}`}>{a.status}</span>
            <span>{new Date(a.created * 1000).toLocaleString()}</span>
            <span>Lang: {a.lang}</span>
            <span>{a.channel === 'phone' ? '📞 phone' : '📱 web'}</span>
            {a.portal_ref && <span>Portal ack: {a.portal_ref}</span>}
            <span>Docs: {a.docs.length}/3</span>
            <a href={`/operator?id=${a.id}`}>Counter view</a>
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

const pct = (x) => (x == null ? '—' : `${Math.round(x * 100)}%`)
const ERR_LABEL = {
  bad_aadhaar_check: 'Aadhaar checksum (misheard digit)', bad_aadhaar: 'Aadhaar length', bad_phone: 'Mobile number',
  bad_ifsc: 'IFSC code', bad_account: 'Account number', bad_date: 'Date', bad_age: 'Age', below_min_age: 'Age below limit',
  bad_name: 'Name', empty: 'Nothing heard',
}

// How we will know it works: the pilot targets from the pitch, measured live.
function Metrics({ m }) {
  const f = m.funnel
  const max = Math.max(1, f.start)
  const steps = [['Started', f.start], ['Chose a scheme', f.scheme], ['Found eligible', f.eligible], ['Submitted', f.submitted]]
  return (
    <section className="metrics">
      <h2>Impact metrics</h2>
      <p className="note">Anonymous session events only: no names or numbers are recorded. Pilot targets in brackets.</p>
      <div className="kpis">
        <div className="kpi"><b>{pct(m.completion_rate)}</b><span>Started → submitted</span></div>
        <div className="kpi"><b>{pct(m.unaided_rate)}</b><span>Finished by voice alone (target 70%)</span></div>
        <div className="kpi"><b>{m.median_minutes ?? '—'}{m.median_minutes != null ? ' min' : ''}</b><span>Median time to apply (target &lt; 15)</span></div>
        <div className="kpi"><b>{pct(m.first_try_rate)}</b><span>Answers right first time</span></div>
        <div className="kpi"><b>{(m.applications?.submitted || 0) + (m.applications?.verification || 0) + (m.applications?.approved || 0)}/{Object.values(m.applications || {}).reduce((a, b) => a + b, 0)}</b><span>Filed on the portal by an operator</span></div>
        <div className="kpi"><b>{m.by_channel?.phone || 0}</b><span>Prepared by phone call (no smartphone)</span></div>
        <div className="kpi"><b>{m.help_asked ?? 0}</b><span>"What does that mean?" answered</span></div>
      </div>
      <div className="funnel">
        {steps.map(([label, n]) => (
          <div key={label}><span>{label}</span><i style={{ width: `${(n / max) * 100}%` }} /><em>{n}</em></div>
        ))}
      </div>
      {m.errors_caught?.length > 0 && (
        <>
          <p className="note" style={{ margin: '12px 0 0' }}>Mistakes caught before submission</p>
          <ul className="caught">
            {m.errors_caught.map((e) => <li key={e.field + e.error}>{ERR_LABEL[e.error] || e.error} · {e.field}: {e.count}</li>)}
          </ul>
        </>
      )}
    </section>
  )
}
