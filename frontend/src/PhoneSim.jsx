import { useEffect, useRef, useState } from 'react'
import { canRecord, browserCanListen, listen, speak, stopSpeaking } from './voice.js'
import { Trace } from './Trace.jsx'

// A basic phone in the browser: the same call engine as the real phone line.
// Voice only, keypad as backup, nothing to read. A transcript can be shown for judges.
const post = (path, body) => fetch(path, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) }).then((r) => r.json())

// Speak a mixed-language prompt (the language menu) sentence by sentence in the right voice.
const scriptLang = (s, fallback) => (/[ఀ-౿]/.test(s) ? 'te' : /[ऀ-ॿ]/.test(s) ? 'hi' : fallback)
async function sayMixed(text, lang, cloud) {
  if (lang) return speak(text, lang, cloud)
  const parts = text.split(/(?<=[.?!।])\s+/).filter(Boolean)
  const groups = []
  for (const p of parts) {
    const l = scriptLang(p, 'en')
    if (groups.length && groups[groups.length - 1].l === l) groups[groups.length - 1].t += ' ' + p
    else groups.push({ l, t: p })
  }
  for (const g of groups) await speak(g.t, g.l, cloud)
}

const KEYS = ['1', '2', '3', '4', '5', '6', '7', '8', '9', '*', '0', '#']

export default function PhoneSim({ embedded = false }) {
  const [cloud, setCloud] = useState(false)
  const [call, setCall] = useState(null) // last engine reply
  const [state, setState] = useState('idle') // idle | ringing | speaking | listening | thinking | ended
  const [keys, setKeys] = useState('')
  const [log, setLog] = useState([])
  const [showLog, setShowLog] = useState(false)
  const [secs, setSecs] = useState(0)
  const ref = useRef({ call: null, keys: '', run: 0, listener: null })

  useEffect(() => { fetch('/api/config').then((r) => r.json()).then((c) => setCloud(!!c.providers?.sarvam)).catch(() => {}) }, [])
  // Real phone line test: Saathi rings an approved number (only when a phone provider is configured).
  const [outbound, setOutbound] = useState(false)
  const [realNum, setRealNum] = useState('')
  const [realMsg, setRealMsg] = useState('')
  useEffect(() => { fetch('/api/health').then((r) => r.json()).then((h) => setOutbound(!!h.phone?.outbound)).catch(() => {}) }, [])
  const callReal = async () => {
    setRealMsg('Calling…')
    const r = await fetch('/api/call/twilio/outbound', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ to: realNum }) })
    const j = await r.json().catch(() => ({}))
    setRealMsg(r.ok ? '📲 Your phone should ring now. Answer it and talk to Saathi.' : `Could not call: ${j.detail || r.status}`)
  }
  useEffect(() => {
    if (!call || state === 'ended' || state === 'idle') return undefined
    const i = setInterval(() => setSecs((x) => x + 1), 1000)
    return () => clearInterval(i)
  }, [call, state])

  const handle = async (reply) => {
    const my = ++ref.current.run
    ref.current.call = reply
    setCall(reply)
    setLog((g) => [...g, ...(reply.trace ? [{ who: 'trace', tr: reply.trace }] : []), { who: 'saathi', text: reply.say }])
    setState('speaking')
    await sayMixed(reply.say, reply.phase === 'lang' ? null : reply.lang, cloud)
    if (my !== ref.current.run) return
    if (reply.end) { setState('ended'); return }
    setState('listening')
    const h = listen(reply.lang || 'hi', { cloud })
    ref.current.listener = h
    const res = await h.promise
    ref.current.listener = null
    if (my !== ref.current.run) return
    send({ text: res.text || '' })
  }

  const send = async ({ text = '', digits = '' }) => {
    ++ref.current.run
    if (text || digits) setLog((g) => [...g, { who: 'you', text: text || `⌨ ${digits}` }])
    setState('thinking')
    const reply = await post('/api/call/turn', { session: ref.current.call.session, text, digits }).catch(() => null)
    if (!reply) { setState('ended'); return }
    handle(reply)
  }

  const dial = async () => {
    setLog([]); setSecs(0); setKeys(''); ref.current.keys = ''
    setState('ringing')
    const reply = await post('/api/call/start', { channel: 'sim' })
    handle(reply)
  }

  const hangUp = () => {
    ++ref.current.run
    ref.current.listener?.stop()
    stopSpeaking()
    setState('ended')
  }

  // Keypad: single keys answer menus and yes/no at once; numbers collect until #.
  const press = (k) => {
    if (!ref.current.call || state === 'ended' || state === 'idle') return
    const exp = ref.current.call.expect
    if (k === '*' || exp !== 'number') {
      ref.current.listener?.stop(); stopSpeaking()
      ref.current.keys = ''; setKeys('')
      return send({ digits: k })
    }
    if (k === '#') {
      const d = ref.current.keys
      ref.current.keys = ''; setKeys('')
      ref.current.listener?.stop(); stopSpeaking()
      return send({ digits: d + '#' })
    }
    // Typing a number: stop listening so silence is not sent while the caller presses keys.
    if (!ref.current.keys) { ++ref.current.run; ref.current.listener?.stop(); setState('keys') }
    ref.current.keys += k
    setKeys(ref.current.keys)
    stopSpeaking()
  }

  const mm = `${String(Math.floor(secs / 60)).padStart(2, '0')}:${String(secs % 60).padStart(2, '0')}`
  const live = call && !['idle', 'ended'].includes(state)
  const voiceOk = browserCanListen || (cloud && canRecord)

  const phone = (
      <div className="phone">
        <div className="phone-screen">
          <p className="phone-carrier">📶 Saathi helpline · demo</p>
          {!call && <p className="phone-big">Call Saathi</p>}
          {call && (
            <>
              <p className="phone-big">{state === 'ended' ? 'Call ended' : 'Sarkari Saathi'}</p>
              <p className="phone-sub">{state === 'ended' ? mm : `${mm} · ${{ ringing: 'calling…', speaking: 'Saathi is speaking', listening: 'listening…', thinking: '…', keys: 'press # when done' }[state] || ''}`}</p>
              {keys && <p className="phone-keys">{keys}</p>}
              {call.menu && <ul className="phone-menu">{call.menu.map((m) => <li key={m.id}><b>{m.key}</b> {m.icon} {m.name}</li>)}<li><b>9</b> 🔎 status</li></ul>}
              {state === 'listening' && <div className="phone-wave" aria-hidden><i /><i /><i /><i /><i /></div>}
            </>
          )}
        </div>
        <div className="phone-pad">
          {KEYS.map((k) => (
            <button key={k} type="button" className="phone-key" onClick={() => press(k)} aria-label={`key ${k}`}>{k}</button>
          ))}
        </div>
        <div className="phone-calls">
          {!live
            ? <button type="button" className="phone-dial" onClick={dial} disabled={!voiceOk} aria-label="Call">📞</button>
            : <button type="button" className="phone-hang" onClick={hangUp} aria-label="Hang up">📞</button>}
        </div>
      </div>
  )
  const realForm = outbound && (
    <form className="phone-real" onSubmit={(e) => { e.preventDefault(); callReal() }}>
      <b>📲 Try it on a real phone</b>
      <span>Saathi calls an approved test number. Answer and apply by voice or keypad.</span>
      <div><input value={realNum} onChange={(e) => setRealNum(e.target.value)} placeholder="Mobile number" inputMode="tel" aria-label="Mobile number to call" />
        <button className="primary" type="submit" disabled={realNum.replace(/\D/g, '').length < 10}>Call me</button></div>
      {realMsg && <span>{realMsg}</span>}
    </form>
  )
  if (embedded) return <div className="phone-embedded">{phone}{realForm}</div>

  return (
    <div className="phone-page">
      <a className="link back" href="/">← Sarkari Saathi</a>
      {phone}

      <aside className="phone-side">
        <h1>Any phone. No app. No reading.</h1>
        <p>This is the same conversation a caller gets on the real phone line: Saathi speaks, the caller answers by voice or with the keypad.</p>
        <ul>
          <li><b>1</b> yes · <b>2</b> no · <b>0</b> hear again · <b>*</b> go back</li>
          <li>Numbers: say them, or type them and press <b>#</b></li>
          <li>Ask “what does that mean?” at any question</li>
          <li>Say “no, it's sixty-two” to correct an answer</li>
        </ul>
        {realForm}
        {!voiceOk && <p className="warn">Voice needs Chrome with a microphone. Keys still work after you start the call.</p>}
        {call?.end && call.app_id && (
          <div className="phone-result">
            <p>Application <b>{call.app_id}</b> is ready for the counter.</p>
            <a className="primary" href={`/operator?id=${call.app_id}`}>🏢 Open it as the MeeSeva operator →</a>
          </div>
        )}
        <button type="button" className="link" onClick={() => setShowLog((x) => !x)}>{showLog ? 'Hide' : 'Show'} transcript and what happens under the hood</button>
        {showLog && (
          <ol className="phone-log">
            {log.map((m, i) => (m.who === 'trace'
              ? <li key={i} className="trace-li"><Trace tr={m.tr} /></li>
              : <li key={i} className={m.who}>{m.who === 'saathi' ? '🗣 ' : '🙋 '}{m.text}</li>))}
          </ol>
        )}
      </aside>
    </div>
  )
}
