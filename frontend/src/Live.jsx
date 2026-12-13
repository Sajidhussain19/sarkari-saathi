import { useEffect, useState } from 'react'
import { Logo } from './components.jsx'

// The office's live screen (or the projector at a demo): while someone talks to Saathi on a
// phone or at the kiosk, their form fills in here field by field. Aadhaar and the caller's
// number are masked by the server before they ever reach this page.
const LANG_NAME = { hi: 'हिंदी · Hindi', te: 'తెలుగు · Telugu', en: 'English' }
const CHANNEL = { twilio: '📞 Real phone call', sim: '📞 Phone call (simulator)', kiosk: '🎧 Office kiosk' }
const CAUGHT = {
  empty: "didn't catch that", bad_name: 'not a name', bad_age: 'not a valid age', below_min_age: "below the scheme's minimum age",
  bad_phone: 'not a valid mobile number', bad_aadhaar: 'Aadhaar must be 12 digits', bad_aadhaar_start: 'Aadhaar cannot start with 0 or 1',
  bad_aadhaar_check: 'Aadhaar check digit is wrong', bad_account: 'not a valid account number', bad_ifsc: 'not a valid IFSC code',
  bad_date: 'not a valid date',
}
const SOURCE = { rules: 'our rules', llm: 'AI', keypad: 'keypad', 'keypad + rules': 'keypad' }

function elapsed(from, now) {
  const s = Math.max(0, Math.round(now - from))
  return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`
}

export default function Live({ embedded = false }) {
  const params = new URLSearchParams(window.location.search)
  const [token, setToken] = useState(() => params.get('token') || sessionStorage.getItem('op.token') || '')
  const [data, setData] = useState(null)
  const [needToken, setNeedToken] = useState(false)
  const [pinned, setPinned] = useState(null)

  useEffect(() => {
    let alive = true
    const q = token ? `?token=${encodeURIComponent(token)}` : ''
    const pull = () =>
      fetch(`/api/call/live${q}`)
        .then((r) => {
          if (r.status === 401) { setNeedToken(true); return null }
          return r.ok ? r.json() : null
        })
        .then((j) => { if (alive && j) { setNeedToken(false); setData(j) } })
        .catch(() => {})
    pull()
    const iv = setInterval(pull, 1000)
    return () => { alive = false; clearInterval(iv) }
  }, [token])

  const list = data?.live || []
  const now = data?.now || Date.now() / 1000
  const main = list.find((x) => x.id === pinned) || list.find((x) => !x.ended) || list[0]
  const others = list.filter((x) => x !== main)

  return (
    <div className={`live ${embedded ? 'live-embedded' : ''}`}>
      {!embedded && <header className="live-top">
        <Logo />
        <span className="live-dot">● LIVE</span>
        <span className="live-title">Office screen — the form fills itself while the person talks</span>
        <a className="live-link" href={`/operator${token ? `?token=${encodeURIComponent(token)}` : ''}`}>Officer's desk →</a>
      </header>}

      {needToken && (
        <form className="op-find live-token" onSubmit={(e) => { e.preventDefault(); sessionStorage.setItem('op.token', token); setNeedToken(false) }}>
          <input type="password" value={token} onChange={(e) => setToken(e.target.value)} placeholder="Operator access code" aria-label="Operator access code" />
          <button className="primary" type="submit">Unlock</button>
        </form>
      )}

      {!main && !needToken && (
        <div className="live-empty">
          <div className="live-pulse">📞</div>
          <h1>Waiting for a call…</h1>
          <p>Call Saathi from a phone, or start at the office kiosk. The form will appear here as the person speaks.</p>
        </div>
      )}

      {main && (
        <main className="live-main">
          <section className="live-card">
            <div className="live-meta">
              <span className="live-chip">{CHANNEL[main.channel] || main.channel}</span>
              {main.lang && <span className="live-chip">{LANG_NAME[main.lang]}</span>}
              {main.caller && <span className="live-chip">{main.caller}</span>}
              <span className="live-chip">⏱ {elapsed(main.started, main.ended ? main.touched : now)}</span>
            </div>
            <h1 className="live-scheme">
              {main.scheme || main.phase_en}
              {main.scheme_local && main.scheme_local !== main.scheme && <small>{main.scheme_local}</small>}
            </h1>
            {main.total > 0 && (
              <div className="live-progress" aria-label={`${main.filled.length} of ${main.total} answers`}>
                <div style={{ width: `${(100 * main.filled.length) / main.total}%` }} />
                <span>{main.filled.length} / {main.total}</span>
              </div>
            )}

            {main.app_id && main.visit?.queue_no && (
              <div className="live-queue">
                <div className="live-qbig"><small>Queue number</small>#{main.visit.queue_no}</div>
                <div className="live-qinfo">
                  <b>🕐 Come {main.visit.when_en}</b>
                  <span>🏪 {main.visit.office.name_en} · token {main.app_id}</span>
                  <span>✅ Sent to the ration shop. No standing in the line.</span>
                </div>
              </div>
            )}
            {main.app_id && !main.visit?.queue_no && (
              <div className="live-done">
                ✅ Sent to the officer's desk · Token <b>{main.app_id}</b>
                <a href={`/operator?id=${main.app_id}${token ? `&token=${encodeURIComponent(token)}` : ''}`}>Open at desk →</a>
              </div>
            )}
            {main.visit && !main.visit.queue_no && (
              <div className="live-done live-visit">{main.visit.queue_no ? <>🎫 Queue <b className="live-q-no">#{main.visit.queue_no}</b> · </> : '🗓 '}Comes <b>{main.visit.when_en}</b> · {main.visit.queue_no ? '🏪' : '📍'} {main.visit.office.name_en}</div>
            )}
            {main.checked && (
              <div className="live-done live-status">🔎 Status check by phone · <b>{main.checked.id}</b> → {main.checked.status}</div>
            )}

            {!main.ended && main.current && (
              <div className="live-now">
                <span className="live-label">{main.current.sub === 'confirm' ? 'Reading back to confirm' : 'Now asking'}</span>
                <div className="live-q">
                  {main.current.icon} {main.current.label}
                  {main.current.label_local !== main.current.label && <small>{main.current.label_local}</small>}
                </div>
                {main.current.pending && <div className="live-pending">“{main.current.pending}” ?</div>}
              </div>
            )}
            {!main.ended && !main.current && <div className="live-now"><span className="live-label">Step</span><div className="live-q">{main.phase_en}</div></div>}

            {main.heard && main.heard.text && (
              <div className={`live-heard ${main.heard.error ? 'bad' : ''}`}>
                <span className="live-label">Heard</span>
                <span className="live-said">“{main.heard.text}”</span>
                {main.heard.value != null && !main.heard.error && <span>→ <b>{String(main.heard.value)}</b></span>}
                {main.heard.error && <span className="live-err">✗ caught: {CAUGHT[main.heard.error] || main.heard.error.replaceAll('_', ' ')} — asked again</span>}
                <span className="live-src">{SOURCE[main.heard.source] || main.heard.source}{main.heard.ms != null ? ` · ${main.heard.ms} ms` : ''}</span>
              </div>
            )}

            {main.filled.length > 0 && (
              <ol className="live-form">
                {main.filled.map((f) => (
                  <li key={f.label} className="live-field">
                    <span className="live-flabel">{f.icon} {f.label}{f.label_local !== f.label && <small> · {f.label_local}</small>}</span>
                    <span className="live-fval">{f.value}</span>
                    {f.value_en && f.value_en !== f.value && <span className="live-fen">{f.value_en}</span>}
                  </li>
                ))}
              </ol>
            )}
          </section>

          {others.length > 0 && (
            <aside className="live-side">
              <h2>Other sessions</h2>
              {others.map((x) => (
                <button key={x.id} type="button" className="live-mini" onClick={() => setPinned(x.id)}>
                  <b>{CHANNEL[x.channel] || x.channel}</b>
                  <span>{x.scheme || x.phase_en} · {x.total ? `${x.filled.length}/${x.total}` : ''} {x.app_id ? `✅ ${x.app_id}` : x.ended ? 'ended' : ''}</span>
                </button>
              ))}
              {pinned && <button type="button" className="live-mini" onClick={() => setPinned(null)}>↺ Follow newest</button>}
            </aside>
          )}
        </main>
      )}
      {!embedded && <p className="live-foot">Aadhaar shows only the last 4 digits · caller number masked · nothing here is stored beyond the application</p>}
    </div>
  )
}
