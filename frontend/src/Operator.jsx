import { useEffect, useRef, useState } from 'react'
import { Logo } from './components.jsx'

// MeeSeva / CSC counter: the operator scans the citizen's QR (or types the number),
// sees the form already filled and checked, verifies the original papers, files it
// on the official portal, and records the portal's acknowledgement number here.
const LANG_NAME = { hi: 'Hindi', te: 'Telugu', en: 'English' }
const CHANNEL = { phone: '📞 Phone call', web: '📱 Smartphone', sim: '📞 Phone call', kiosk: '🎧 Office kiosk' }

function visitShort(ts) {
  const d = new Date(ts * 1000)
  return d.toLocaleString('en-IN', { weekday: 'short', hour: 'numeric', minute: '2-digit', timeZone: 'Asia/Kolkata' })
}

function fmt(f) {
  if (!f.value) return '—'
  if (f.type === 'aadhaar') return `XXXX XXXX ${String(f.value).slice(-4)}`
  if (f.type === 'date') {
    const d = new Date(f.value)
    return Number.isNaN(d.getTime()) ? f.value : d.toLocaleDateString('en-IN', { day: '2-digit', month: 'short', year: 'numeric' })
  }
  return f.value
}

// The officer/dealer says when they are available today. Each person gets a 5-minute slot inside it;
// once the slots are used up, the next person is told to come after some time.
function Availability({ token }) {
  const [shop, setShop] = useState(() => localStorage.getItem('op.shop') || '2104')
  const [start, setStart] = useState('16:00')
  const [end, setEnd] = useState('17:00')
  const [info, setInfo] = useState(null)
  const [msg, setMsg] = useState('')
  const tq = token ? `&token=${encodeURIComponent(token)}` : ''
  const load = () => fetch(`/api/operator/availability?shop=${encodeURIComponent(shop)}${tq}`).then((r) => (r.ok ? r.json() : null)).then((j) => {
    if (!j) return
    setInfo(j)
    if (j.set) {
      const hm = (m) => `${String(Math.floor(m / 60)).padStart(2, '0')}:${String(m % 60).padStart(2, '0')}`
      setStart(hm(j.start_min)); setEnd(hm(j.end_min))
    }
  }).catch(() => {})
  useEffect(() => { load(); const iv = setInterval(load, 5000); return () => clearInterval(iv) }, [shop, token]) // eslint-disable-line react-hooks/exhaustive-deps
  const save = async (e) => {
    e.preventDefault()
    localStorage.setItem('op.shop', shop)
    const r = await fetch(`/api/operator/availability${token ? `?token=${encodeURIComponent(token)}` : ''}`, {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ shop, start, end }) })
    if (r.ok) { setInfo(await r.json()); setMsg('Saved. New applicants get slots in this window.') } else setMsg('Could not save: check the times.')
  }
  const slots = info?.set ? info.slots : null
  return (
    <section className="avail">
      <form className="avail-form" onSubmit={save}>
        <b>🕐 When are you available today?</b>
        <label>Ration shop no. <input value={shop} onChange={(e) => setShop(e.target.value.replace(/\D/g, ''))} inputMode="numeric" size={6} /></label>
        <label>From <input type="time" value={start} onChange={(e) => setStart(e.target.value)} required /></label>
        <label>To <input type="time" value={end} onChange={(e) => setEnd(e.target.value)} required /></label>
        <button className="primary" type="submit">Save hours</button>
      </form>
      {slots != null ? (
        <div className="avail-stats">
          <span><b>{slots}</b> slots × {info.minutes_per_person} min</span>
          <span className="booked"><b>{info.booked}</b> booked</span>
          <span className={info.left ? 'left' : 'full'}><b>{info.left}</b> {info.left ? 'left' : 'left · new applicants are told to come later'}</span>
        </div>
      ) : <p className="avail-note">Not set for today: applicants get the next 5-minute slot in shop hours.</p>}
      {msg && <p className="avail-note">{msg}</p>}
    </section>
  )
}

export default function Operator() {
  const params = new URLSearchParams(window.location.search)
  const [token, setToken] = useState(() => params.get('token') || sessionStorage.getItem('op.token') || '')
  const [id, setId] = useState(params.get('id') || '')
  const [app, setApp] = useState(null)
  const [err, setErr] = useState('')
  const [needToken, setNeedToken] = useState(false)
  const [seen, setSeen] = useState({})
  const [portalRef, setPortalRef] = useState('')
  const [reason, setReason] = useState('')
  const [copied, setCopied] = useState('')
  const [scanning, setScanning] = useState(false)
  const opened = useRef(Date.now())

  const q = token ? `?token=${encodeURIComponent(token)}` : ''
  const norm = (x) => {
    const m = String(x).match(/SS-?\d{4}-?\d{4}/i)
    if (m) return m[0].toUpperCase().replace(/^SS-?(\d{4})-?(\d{4})$/, 'SS-$1-$2')
    const d = String(x).replace(/\D/g, '')
    return d.length === 8 ? `SS-${d.slice(0, 4)}-${d.slice(4)}` : String(x).trim().toUpperCase()
  }

  const load = async (raw = id) => {
    const appId = norm(raw)
    if (!appId) return
    setErr(''); setApp(null)
    const r = await fetch(`/api/operator/applications/${encodeURIComponent(appId)}${q}`)
    if (r.status === 401) { setNeedToken(true); return }
    if (!r.ok) { setErr(`No application found for ${appId}. Check the number with the citizen.`); return }
    setNeedToken(false)
    setApp(await r.json())
    setId(appId)
    opened.current = Date.now()
    window.history.replaceState(null, '', `/operator?id=${appId}`)
  }

  useEffect(() => { if (id) load(id) }, []) // eslint-disable-line

  // The desk inbox: new applications from the phone line, the kiosk and smartphones, refreshed live.
  const [filter, setFilter] = useState('')
  const [view, setView] = useState('All')
  const [offline, setOffline] = useState(false)
  const [queue, setQueue] = useState(null)
  useEffect(() => {
    if (app) return undefined
    let alive = true
    const pull = () => fetch(`/api/operator/queue${q}`).then((r) => (r.ok ? r.json() : { locked: r.status === 401 })).then((j) => { if (!alive) return; setOffline(!j.waiting); if (j.locked) { setNeedToken(true); setQueue(null) } else if (j.waiting) setQueue(j.waiting) }).catch(() => { if (alive) setOffline(true) })
    pull()
    const i = setInterval(pull, 4000)
    return () => { alive = false; clearInterval(i) }
  }, [app, q])

  const copy = async (key, text) => {
    try { await navigator.clipboard.writeText(text); setCopied(key); setTimeout(() => setCopied(''), 1200) } catch { /* no clipboard */ }
  }

  const act = async (path, body) => {
    const r = await fetch(`/api/operator/applications/${app.id}/${path}${q}`, {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body),
    })
    if (r.ok) load(app.id)
    else setErr('Could not save. Please try again.')
  }

  const allSeen = app && app.documents.every((d) => seen[d.id])
  const visible = (queue || []).filter(a => {
    const group = a.scheme === 'ration_card' ? 'Ration' : 'Pensions'
    return (view === 'All' || view === group) && [a.id,a.name,a.office,a.scheme_name,a.channel,a.lang].join(' ').toLowerCase().includes(filter.trim().toLowerCase())
  })
  const minutes = Math.max(1, Math.round((Date.now() - opened.current) / 60000))

  return (
    <div className="operator">
      <header className="top"><Logo small /><h1>Officer desk</h1><a className="op-live" href={`/live${q}`}>📺 Live calls</a></header>

      <form className="op-find" onSubmit={(e) => { e.preventDefault(); load() }}>
        <input value={id} onChange={(e) => setId(e.target.value)} placeholder="SS-1234-5678" aria-label="Application number" />
        <button className="primary" type="submit">Open</button>
        {'BarcodeDetector' in window && <button type="button" className="secondary" onClick={() => setScanning(true)}>📷 Scan QR</button>}
      </form>
      <p className="op-hint">Scan the QR on the citizen's phone or printout with any phone camera, or type the number they read out.</p>
      {scanning && <Scanner onCode={(c) => { setScanning(false); load(c) }} onClose={() => setScanning(false)} />}

      {needToken && (
        <form className="op-find" onSubmit={(e) => { e.preventDefault(); sessionStorage.setItem('op.token', token); load() }}>
          <input type="password" value={token} onChange={(e) => setToken(e.target.value)} placeholder="Operator access code" aria-label="Operator access code" />
          <button className="primary" type="submit">Unlock</button>
        </form>
      )}
      {err && <p className="warn">{err}</p>}

      {!app && !needToken && <div role="status" style={{color:offline?'#a53816':'#11675c',fontWeight:600,margin:'16px 0'}}>{offline ? 'Refresh failed · reconnecting…' : queue ? '● Connected · refreshes every 4 seconds' : 'Loading applications…'}</div>}
      {!app && !needToken && <Availability token={token} />}
      {!app && queue && (
        <section className="op-inbox">
          <div style={{background:'#083e49',color:'white',borderRadius:18,padding:20,marginBottom:16}}>
            <div style={{fontSize:13,letterSpacing:2,fontWeight:700}}>WAITING FOR REVIEW</div>
            <div style={{display:'flex',gap:10,margin:'16px 0',flexWrap:'wrap'}}>
              {['All','Ration','Pensions'].map(group => <button key={group} type="button" aria-pressed={view===group} onClick={()=>setView(group)}
                style={{flex:1,minWidth:78,background:view===group?'#b9f4da':'#205560',color:view===group?'#083e49':'white',border:0,borderRadius:12,padding:'12px 6px',cursor:'pointer'}}>
                <strong style={{display:'block',fontSize:26}}>{queue.filter(a=>group==='All'||(group==='Ration')===(a.scheme==='ration_card')).length}</strong>{group}
              </button>)}
            </div>
            <input type="search" aria-label="Filter waiting applications" placeholder="Search by name, shop or token" value={filter} onChange={e=>setFilter(e.target.value)} style={{boxSizing:'border-box',width:'100%',fontSize:16,padding:12,border:0,borderRadius:10,background:'white',color:'#083e49'}} />
          </div>
          <h2>Applications <span>{visible.length}</span></h2>
          {queue.length>0 && !visible.length && <p>No matches. Try another service or search.</p>}
          {queue.length === 0 && <p className="op-hint">No new applications. They appear here as soon as someone finishes on the phone or the kiosk.</p>}
          <ul>
            {visible.map((a) => (
              <li key={a.id}>
                <button type="button" onClick={() => load(a.id)}>
                  <b>{a.id}</b>
                  <span>{a.name || '—'}</span>
                  <span>{a.scheme_name}</span>
                  <span>{CHANNEL[a.channel] || a.channel} · {LANG_NAME[a.lang] || a.lang}</span>
                  {a.visit_at ? <span className="op-visit">{a.queue_no ? `#${a.queue_no} · ` : ''}🕐 {visitShort(a.visit_at)}{a.office ? ` · ${a.office.replace(/^(MeeSeva Centre|Common Service Centre), /, '')}` : ''}</span>
                    : <span>{Math.max(0, Math.round((Date.now() / 1000 - a.created) / 60))} min ago</span>}
                </button>
              </li>
            ))}
          </ul>
        </section>
      )}

      {app && (
        <article className="op-card">
          <button type="button" className="link" onClick={() => { setApp(null); setSeen({}); setPortalRef(''); setReason(''); setId(''); window.history.replaceState(null, '', '/operator') }}>← Desk inbox</button>
          <div className="op-head">
            <div>
              <p className="op-id">{app.id}</p>
              <p className="op-scheme">{app.scheme_name.en}{app.lang !== 'en' ? ` · ${app.scheme_name[app.lang]}` : ''}</p>
            </div>
            <span className={`status-pill ${app.status}`}>{{ prepared: 'Ready to file', submitted: 'Filed on portal', verification: 'Under verification', approved: 'Approved', rejected: 'Sent back' }[app.status] || app.status}</span>
          </div>
          {app.registration && <p className={`op-reg ${app.registration}`}>{app.registration === 'existing' ? '🔁 Already registered: update / details only' : '🆕 New registration: eligibility checked (3 questions)'}</p>}
          {app.visit && <p className="op-visitbox">{app.visit.queue_no ? <>🎫 Queue <b>#{app.visit.queue_no}</b> · </> : null}🕐 Comes <b>{app.visit.when}</b> · {app.visit.queue_no ? '🏪' : '📍'} {app.visit.office.name}</p>}
          <p className="op-meta">
            {CHANNEL[app.channel] || app.channel} · spoken in {LANG_NAME[app.lang] || app.lang} ·
            prepared {new Date(app.created * 1000).toLocaleString('en-IN', { dateStyle: 'medium', timeStyle: 'short' })} ·
            {app.consent ? ' ✓ citizen consented to share' : ' ⚠ no consent recorded'}
          </p>

          <h2>1 · Copy into the portal</h2>
          <p className="op-hint">Every value was read back to the citizen and confirmed by them. Use fictional details only in this demo.</p>
          <table className="op-table">
            <tbody>
              {app.fields.map((f) => (
                <tr key={f.id}>
                  <th>{f.label.en}<small>{f.label[app.lang] !== f.label.en ? f.label[app.lang] : ''}</small></th>
                  <td>
                    <span className="op-val">{f.value_en && f.value_en !== f.value && ['name', 'text'].includes(f.type) ? f.value_en : fmt(f)}</span>
                    {f.value_en && f.value_en !== f.value && ['name', 'text'].includes(f.type) && <small className="op-en">as spoken: {f.value}</small>}
                    {f.type === 'aadhaar' && <small className="op-en">Only the last 4 digits are stored. Type the full number from the original card.</small>}
                  </td>
                  <td className="op-copy">
                    {f.type !== 'aadhaar' && f.value && !(f.type === 'card' && String(f.value).startsWith('XXXX')) && (
                      <button type="button" className="ghost" onClick={() => copy(f.id, f.value_en && f.type !== 'date' ? f.value_en : f.value)}>
                        {copied === f.id ? '✓' : 'Copy'}
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>

          <h2>2 · Check the original papers</h2>
          <ul className="op-docs">
            {app.documents.map((d) => (
              <li key={d.id}>
                <label>
                  <input type="checkbox" checked={!!seen[d.id]} onChange={(e) => setSeen({ ...seen, [d.id]: e.target.checked })} />
                  {d.label.en} <small>{d.label[app.lang] !== d.label.en ? d.label[app.lang] : ''}</small>
                </label>
                {d.photo && <a href={`/api/operator/applications/${app.id}/docs/${d.id}${q}`} target="_blank" rel="noreferrer">photo sent ↗</a>}
              </li>
            ))}
          </ul>

          <h2>3 · File on the official portal</h2>
          {app.status === 'prepared' ? (
            <div className="op-actions">
              <form onSubmit={(e) => { e.preventDefault(); act('submit', { portal_ref: portalRef }) }}>
                <input value={portalRef} onChange={(e) => setPortalRef(e.target.value)} placeholder="Portal acknowledgement no." aria-label="Portal acknowledgement number" />
                <button className="primary" type="submit" disabled={!allSeen || portalRef.trim().length < 3}>✓ Mark as filed</button>
              </form>
              {!allSeen && <p className="op-hint">Tick every original document first.</p>}
              {portalRef.trim().length < 3 && <p className="op-hint">Enter the portal acknowledgement number (at least 3 characters) to enable Mark as filed. For fictional demo records, use a reference beginning DEMO-.</p>}
              <form onSubmit={(e) => { e.preventDefault(); act('return', { reason }) }}>
                <input value={reason} onChange={(e) => setReason(e.target.value)} placeholder="Reason, e.g. death certificate missing" aria-label="Reason to send back" />
                <button className="secondary" type="submit" disabled={reason.trim().length < 3}>Send back</button>
              </form>
            </div>
          ) : (
            <p className="op-done">
              {app.status === 'rejected' ? `Sent back: ${app.reason}` : `✓ Filed on the portal · acknowledgement ${app.portal_ref || '—'}`}
              {app.status !== 'rejected' && <span> · The citizen sees this when they check their number.</span>}
            </p>
          )}
          {app.status === 'prepared' && <p className="op-hint">Opened {minutes} min ago. No retyping from paper, no re-asking the citizen.</p>}
        </article>
      )}
    </div>
  )
}

// Camera QR scan where the browser supports it (Chrome on Android and ChromeOS).
function Scanner({ onCode, onClose }) {
  const video = useRef(null)
  useEffect(() => {
    let stream
    let stop = false
    const det = new window.BarcodeDetector({ formats: ['qr_code'] })
    navigator.mediaDevices.getUserMedia({ video: { facingMode: 'environment' } }).then((s) => {
      stream = s
      video.current.srcObject = s
      video.current.play()
      const tick = async () => {
        if (stop) return
        try {
          const codes = await det.detect(video.current)
          if (codes[0]) { onCode(codes[0].rawValue); return }
        } catch { /* frame not ready */ }
        requestAnimationFrame(tick)
      }
      tick()
    }).catch(onClose)
    return () => { stop = true; stream?.getTracks().forEach((t) => t.stop()) }
  }, []) // eslint-disable-line
  return (
    <div className="scanner">
      <video ref={video} playsInline muted />
      <button className="secondary" onClick={onClose}>Close</button>
    </div>
  )
}
