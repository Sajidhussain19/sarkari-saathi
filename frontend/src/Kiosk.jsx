import { useEffect, useRef, useState } from 'react'
import { canRecord, browserCanListen, listen, speak, stopSpeaking } from './voice.js'
import { Trace } from './Trace.jsx'

// A talking help desk at the government office: a screen with headphones.
// Every question is spoken in the headphones AND shown in large text, and every answer can be
// given by voice, by touch (Yes / No), on an on-screen keypad, or typed. So it works for people
// who cannot read, see, hear or speak. The finished application goes straight to the officer's desk.
// Same conversation engine as the phone call.
const post = (path, body) => fetch(path, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) }).then((r) => r.json())

const UI = {
  title: { hi: 'बोलकर फ़ॉर्म भरिए', te: 'మాట్లాడి ఫారం నింపండి', en: 'Fill your form by talking' },
  headphones: { hi: 'कृपया हेडफ़ोन पहनिए', te: 'దయచేసి హెడ్‌ఫోన్ పెట్టుకోండి', en: 'Please wear the headphones' },
  yes: { hi: 'हाँ', te: 'అవును', en: 'Yes' },
  no: { hi: 'ना', te: 'కాదు', en: 'No' },
  repeat: { hi: 'दोबारा सुनें', te: 'మళ్ళీ వినండి', en: 'Hear again' },
  checkStatus: { hi: 'मेरा आवेदन कहाँ तक पहुँचा?', te: 'నా దరఖాస్తు స్థితి', en: 'Check my application' },
  back: { hi: 'पीछे', te: 'వెనక్కి', en: 'Back' },
  help: { hi: 'मतलब समझाइए', te: 'అర్థం చెప్పండి', en: 'What does it mean?' },
  speak: { hi: 'बोलिए', te: 'మాట్లాడండి', en: 'Speak' },
  listening: { hi: 'सुन रही हूँ… बोलिए', te: 'వింటున్నాను… మాట్లాడండి', en: 'Listening… speak now' },
  speaking: { hi: 'साथी बोल रही है', te: 'సాథీ మాట్లాడుతోంది', en: 'Saathi is speaking' },
  typeHere: { hi: 'या यहाँ लिखिए', te: 'లేదా ఇక్కడ రాయండి', en: 'Or type here' },
  ok: { hi: 'ठीक है', te: 'సరే', en: 'OK' },
  answers: { hi: 'आपके जवाब', te: 'మీ సమాధానాలు', en: 'Your answers' },
  question: { hi: 'सवाल', te: 'ప్రశ్న', en: 'Question' },
  of: { hi: 'में से', te: 'లో', en: 'of' },
  token: { hi: 'आपका टोकन नंबर', te: 'మీ టోకెన్ నంబర్', en: 'Your token number' },
  sent: { hi: 'आवेदन अधिकारी की डेस्क पर भेज दिया गया', te: 'దరఖాస్తు అధికారి డెస్క్‌కు పంపబడింది', en: 'Your application is at the officer\'s desk' },
  bring: { hi: 'ये असली कागज़ काउंटर पर दिखाइए', te: 'ఈ అసలు పత్రాలు కౌంటర్‌లో చూపించండి', en: 'Show these original papers at the counter' },
  next: { hi: 'अगला व्यक्ति', te: 'తర్వాతి వ్యక్తి', en: 'Next person' },
  clearing: { hi: 'स्क्रीन साफ़ होगी', te: 'స్క్రీన్ క్లియర్ అవుతుంది', en: 'Screen clears in' },
  ended: { hi: 'बातचीत ख़त्म हुई', te: 'సంభాషణ ముగిసింది', en: 'The conversation has ended' },
}
const HELP_PHRASE = { hi: 'इसका क्या मतलब है', te: 'అంటే ఏమిటి', en: 'what does that mean' }
const LANGS = [['hi', 'हिंदी', '1'], ['te', 'తెలుగు', '2'], ['en', 'English', '3']]
const IDLE_RESET_MS = 3 * 60 * 1000
const DONE_RESET_S = 60

export default function Kiosk() {
  const [cloud, setCloud] = useState(false)
  const [r, setR] = useState(null) // last engine reply
  const [lang, setLang] = useState('te')
  const [mode, setMode] = useState('idle') // idle | speaking | listening | waiting | thinking | done | ended
  const [typed, setTyped] = useState('')
  const [countdown, setCountdown] = useState(DONE_RESET_S)
  const [traces, setTraces] = useState([])
  const [hood, setHood] = useState(false)
  const run = useRef(0)
  const listener = useRef(null)
  const sess = useRef(null)
  const lastTouch = useRef(Date.now())
  const t = (k) => UI[k][lang] || UI[k].en

  useEffect(() => { fetch('/api/config').then((x) => x.json()).then((c) => setCloud(!!c.providers?.sarvam)).catch(() => {}) }, [])

  // Privacy: clear the screen after a finished application, or if someone walks away mid-way.
  useEffect(() => {
    if (mode === 'done' || mode === 'ended') {
      setCountdown(DONE_RESET_S)
      const i = setInterval(() => setCountdown((c) => { if (c <= 1) { reset(); return DONE_RESET_S } return c - 1 }), 1000)
      return () => clearInterval(i)
    }
    if (mode === 'idle') return undefined
    const i = setInterval(() => { if (Date.now() - lastTouch.current > IDLE_RESET_MS) reset() }, 5000)
    return () => clearInterval(i)
  }, [mode]) // eslint-disable-line

  const reset = () => {
    ++run.current
    listener.current?.stop(); stopSpeaking()
    sess.current = null
    setR(null); setTyped(''); setMode('idle'); setTraces([])
  }

  const canVoice = browserCanListen || (cloud && canRecord)

  const handle = async (reply) => {
    const my = ++run.current
    setR(reply)
    if (reply.trace) setTraces((x) => [reply.trace, ...x].slice(0, 30))
    setTyped('')
    if (reply.lang) setLang(reply.lang)
    setMode('speaking')
    await speak(reply.say, reply.lang || lang, cloud)
    if (my !== run.current) return
    if (reply.end) { setMode(reply.app_id ? 'done' : 'ended'); return }
    if (!canVoice) { setMode('waiting'); return }
    listenOnce(my)
  }

  const listenOnce = async (my = ++run.current) => {
    setMode('listening')
    const h = listen(sess.current?.lang || lang, { cloud })
    listener.current = h
    const res = await h.promise
    listener.current = null
    if (my !== run.current) return
    // On a kiosk, silence is not an answer: wait for a tap or the Speak button instead.
    if (!res.text) { setMode('waiting'); return }
    send({ text: res.text })
  }

  const send = async ({ text = '', digits = '' }) => {
    lastTouch.current = Date.now()
    ++run.current
    listener.current?.stop(); stopSpeaking()
    setMode('thinking')
    const reply = await post('/api/call/turn', { session: sess.current.session, text, digits }).catch(() => null)
    if (!reply) { setMode('ended'); return }
    handle(reply)
  }

  const start = async (code, l) => {
    lastTouch.current = Date.now()
    setLang(l)
    setMode('thinking')
    const first = await post('/api/call/start', { channel: 'kiosk' })
    sess.current = { session: first.session, lang: l }
    const reply = await post('/api/call/turn', { session: first.session, digits: code })
    handle(reply)
  }

  // Touch stops the voice so the person is never talked over.
  const touch = () => { lastTouch.current = Date.now(); ++run.current; listener.current?.stop(); stopSpeaking(); setMode('waiting') }

  if (!r || mode === 'idle') {
    return (
      <div className="kiosk kiosk-idle">
        <p className="kiosk-brand">सरकारी साथी · సర్కారీ సాథీ · Sarkari Saathi</p>
        <p className="kiosk-big">🎧 {UI.headphones.hi} · {UI.headphones.te} · {UI.headphones.en}</p>
        <div className="kiosk-langs">
          {LANGS.map(([l, name, code]) => (
            <button key={l} type="button" className="kiosk-lang" onClick={() => start(code, l)} disabled={mode === 'thinking'}>
              <span>{name}</span><small>{UI.title[l]}</small>
            </button>
          ))}
        </div>
        <p className="kiosk-foot">🗣 voice · 👆 touch · ⌨ keypad · 👁 every question on screen — free, no agent needed</p>
      </div>
    )
  }

  const exp = r.expect
  const f = r.field
  return (
    <div className="kiosk">
      <header className="kiosk-top">
        <span className="kiosk-brand">Sarkari Saathi</span>
        {r.scheme && <span className="kiosk-scheme">{r.scheme}</span>}
        {f && <span className="kiosk-progress">{t('question')} {f.index + 1} {t('of')} {f.total}</span>}
        <button type="button" className="kiosk-hood" onClick={() => setHood((x) => !x)} aria-pressed={hood}>⚙ {hood ? 'Hide' : 'Under the hood'}</button>
        <button type="button" className="kiosk-exit" onClick={reset} aria-label="Start over">✕</button>
      </header>

      <main className="kiosk-main">
        <section className="kiosk-q">
          <p className={`kiosk-state ${mode}`} aria-hidden>
            {mode === 'speaking' && <>🔊 {t('speaking')}</>}
            {mode === 'listening' && <><i className="kiosk-dot" /> 🎤 {t('listening')}</>}
            {mode === 'thinking' && '…'}
          </p>
          {mode !== 'done' && <p className="kiosk-say" aria-live="polite">{r.say}</p>}
          {f?.sub === 'confirm' && f.heard && <p className="kiosk-heard">{f.heard}</p>}

          {mode === 'done' ? (
            <div className="kiosk-done">
              <p className="kiosk-sent" aria-live="polite">✓ {t('sent')}</p>
              {r.visit?.queue_no && (
                <div className="kiosk-queue">
                  <p className="kiosk-token-label">🎫 Queue · कतार · క్యూ</p>
                  <p className="kiosk-qno">{r.visit.queue_no}</p>
                  <p className="kiosk-qwhen">🕐 {r.visit.when}</p>
                </div>
              )}
              <p className="kiosk-token-label">{t('token')}</p>
              <p className="kiosk-token">{r.app_id}</p>
              {r.docs && <><p className="kiosk-token-label">{t('bring')}</p><ul className="kiosk-docs">{r.docs.map((d) => <li key={d}>📄 {d}</li>)}</ul></>}
              <button type="button" className="kiosk-btn wide" onClick={reset}>{t('next')} → <small>({t('clearing')} {countdown}s)</small></button>
            </div>
          ) : mode === 'ended' ? (
            <div className="kiosk-done">
              <p className="kiosk-sent">{t('ended')}</p>
              <button type="button" className="kiosk-btn wide" onClick={reset}>{t('next')} →</button>
            </div>
          ) : (
            <div className="kiosk-answer">
              {r.menu && (
                <div className="kiosk-menu">
                  {r.menu.map((m) => (
                    <button key={m.id} type="button" className={`kiosk-service s-${m.id}`} onClick={() => send({ digits: m.key })}>
                      <i>{m.icon}</i><span>{m.name}</span><small>{m.key}</small>
                    </button>
                  ))}
                </div>
              )}
              {exp === 'yesno' && (
                <div className="kiosk-yesno">
                  <button type="button" className="kiosk-yes" onClick={() => send({ digits: '1' })}>✓ {t('yes')}</button>
                  <button type="button" className="kiosk-no" onClick={() => send({ digits: '2' })}>✗ {t('no')}</button>
                </div>
              )}
              {exp === 'number' && (
                <div className="kiosk-num">
                  <p className="kiosk-numview" aria-live="polite">{typed || '—'}</p>
                  <div className="kiosk-pad">
                    {['1', '2', '3', '4', '5', '6', '7', '8', '9', '⌫', '0', '✓'].map((k) => (
                      <button key={k} type="button" className={`kiosk-key ${k === '✓' ? 'go' : ''}`} aria-label={k === '⌫' ? 'delete' : k === '✓' ? 'OK' : k}
                        onClick={() => {
                          touch()
                          if (k === '⌫') setTyped((x) => x.slice(0, -1))
                          else if (k === '✓') { if (typed) send({ digits: typed + '#' }) }
                          else setTyped((x) => (x + k).slice(0, 18))
                        }}>{k}</button>
                    ))}
                  </div>
                </div>
              )}
              {exp === 'speech' && (
                <form className="kiosk-text" onSubmit={(e) => { e.preventDefault(); if (typed.trim()) send({ text: typed.trim() }) }}>
                  <input value={typed} onFocus={touch} onChange={(e) => { touch(); setTyped(e.target.value) }} placeholder={t('typeHere')} aria-label={t('typeHere')} />
                  <button type="submit" className="kiosk-btn">{t('ok')}</button>
                </form>
              )}
              <div className="kiosk-tools">
                {canVoice && <button type="button" className="kiosk-btn mic" onClick={() => { stopSpeaking(); listenOnce() }} disabled={mode === 'listening'}>🎤 {t('speak')}</button>}
                {r.phase === 'intent' && <button type="button" className="kiosk-btn" onClick={() => send({ digits: '9' })}>🔎 {t('checkStatus')}</button>}
                <button type="button" className="kiosk-btn" onClick={() => send({ digits: '0' })}>🔁 {t('repeat')}</button>
                {f && f.sub === 'ask' && <button type="button" className="kiosk-btn" onClick={() => send({ text: HELP_PHRASE[lang] })}>❓ {t('help')}</button>}
                <button type="button" className="kiosk-btn" onClick={() => send({ digits: '*' })}>⬅ {t('back')}</button>
              </div>
            </div>
          )}
        </section>

        {hood && (
          <aside className="kiosk-hoodpanel">
            <h2>Under the hood</h2>
            <p>Newest first: what was heard, what it became, who decided, and what was checked.</p>
            {traces.length === 0 ? <p>Answer a question to see it here.</p> : traces.map((tr, i) => <Trace key={i} tr={tr} />)}
          </aside>
        )}
        {!hood && r.filled?.length > 0 && (
          <aside className="kiosk-filled">
            <h2>{t('answers')}</h2>
            <dl>{r.filled.map((x) => <div key={x.label}><dt>{x.label}</dt><dd>{x.value}</dd></div>)}</dl>
          </aside>
        )}
      </main>
    </div>
  )
}
