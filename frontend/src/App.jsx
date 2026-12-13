import { useCallback, useEffect, useRef, useState } from 'react'
import { LANGS, shown, spoken, t } from './i18n.js'
import { browserCanListen, canRecord, listen, speak, stopSpeaking } from './voice.js'
import { Logo, MicButton, Progress, FormCard, Keypad, TextFallback, Docs } from './components.jsx'
import Admin from './Admin.jsx'
import Operator from './Operator.jsx'
import PhoneSim from './PhoneSim.jsx'
import Kiosk from './Kiosk.jsx'
import Live from './Live.jsx'
import QRCode from 'qrcode'

const SAVE_KEY = 'saathi.v1'
const api = async (path, body) => {
  const r = await fetch(path, body ? { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) } : undefined)
  const j = await r.json().catch(() => ({}))
  if (!r.ok) throw Object.assign(new Error('api'), { status: r.status, body: j })
  return j
}

// Which field the user wants to change during review ("naam galat hai").
const FIELD_WORDS = [
  ['husband_name', ['pati', 'पति', 'husband', 'భర్త']],
  ['death_date', ['tarikh', 'तारीख', 'date', 'తేదీ', 'dehant', 'देहांत']],
  ['age', ['umar', 'umr', 'उम्र', 'age', 'వయస్సు']],
  ['village', ['gaon', 'gaanv', 'गाँव', 'गांव', 'village', 'shahar', 'शहर', 'town', 'గ్రామం', 'ఊరు']],
  ['district', ['zila', 'jila', 'ज़िला', 'जिला', 'district', 'జిల్లా']],
  ['mobile', ['mobile', 'मोबाइल', 'phone', 'फ़ोन', 'फोन', 'మొబైల్', 'ఫోన్']],
  ['aadhaar', ['aadhaar', 'aadhar', 'आधार', 'ఆధార్']],
  ['ifsc', ['ifsc', 'आईएफएससी', 'code', 'कोड', 'కోడ్']],
  ['bank_account', ['khata', 'खाता', 'account', 'अकाउंट', 'ఖాతా', 'bank', 'बैंक']],
  ['full_name', ['naam', 'नाम', 'name', 'పేరు']],
]

export default function App() {
  if (window.location.pathname.startsWith('/admin')) return <Admin />
  if (window.location.pathname.startsWith('/operator')) return <Operator />
  if (window.location.pathname.startsWith('/call')) return <PhoneSim />
  if (window.location.pathname.startsWith('/kiosk')) return <Kiosk />
  if (window.location.pathname.startsWith('/live')) return <Live />
  return <Saathi />
}

function Saathi() {
  const [cfg, setCfg] = useState(null)
  const [s, setS] = useState({
    lang: null, phase: 'lang', scheme: null, eligIdx: 0, fieldIdx: 0, sub: 'ask', pending: null,
    data: {}, docs: {}, failures: 0, fallback: false, fromReview: false, appId: null, status: null,
  })
  const [log, setLog] = useState([])
  const [voice, setVoice] = useState('idle') // idle | speaking | listening | thinking
  const [interim, setInterim] = useState('')
  const [level, setLevel] = useState(0)
  const [saved, setSaved] = useState(null)
  const sRef = useRef(s)
  sRef.current = s
  const cfgRef = useRef(cfg)
  cfgRef.current = cfg
  const listenRef = useRef(null)
  const runId = useRef(0)
  // Always call the latest handler: voice results arrive asynchronously and must not use a stale closure.
  const handleRef = useRef(null)

  useEffect(() => {
    api('/api/config').then(setCfg).catch(() => setCfg({ error: true }))
    try { const j = JSON.parse(localStorage.getItem(SAVE_KEY)); if (j?.lang && j.phase !== 'done') setSaved(j) } catch { /* storage unavailable */ }
  }, [])

  // Save progress after every answer so a dropped connection loses nothing.
  useEffect(() => {
    if (!s.lang || s.phase === 'lang') return
    try {
      if (s.phase === 'done') localStorage.removeItem(SAVE_KEY)
      else localStorage.setItem(SAVE_KEY, JSON.stringify({ ...s, docs: {}, pending: null, sub: 'ask' }))
    } catch { /* private mode */ }
  }, [s])

  const cloud = !!cfg?.providers?.sarvam
  const lang = s.lang || 'hi'
  const set = (patch) => setS((p) => ({ ...p, ...patch }))
  // The questions, fields and documents of the scheme she is applying for.
  const F = (st) => {
    const c = cfgRef.current
    const sc = c.schemes[st.scheme || 'widow_pension']
    return {
      name: sc.name,
      elig: sc.eligibility,
      fields: sc.fields.map((id) => c.fields.find((f) => f.id === id)),
      docs: sc.documents.map((id) => c.documents.find((d) => d.id === id)),
      minAge: sc.min_age,
    }
  }
  const flow = cfg && !cfg.error ? F(s) : null
  const field = flow?.fields[s.fieldIdx]

  // Anonymous funnel events for the impact metrics (no names or numbers are sent).
  const session = useRef(null)
  const startedAt = useRef(0)
  const track = (type, extra = {}) => {
    try {
      fetch('/api/events', {
        method: 'POST', keepalive: true, headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ session: session.current || 'none', type, lang: sRef.current.lang, scheme: sRef.current.scheme, ...extra }),
      }).catch(() => {})
    } catch { /* metrics must never break the flow */ }
  }

  // ------------------------------------------------------------ speak & listen
  const say = useCallback(async (text, l = sRef.current.lang) => {
    setLog((g) => [...g.slice(-30), { who: 'saathi', text }])
    setVoice('speaking')
    await speak(text, l, cloud)
    setVoice('idle')
  }, [cloud])

  const startListening = useCallback(() => {
    const my = ++runId.current
    listenRef.current?.stop()
    setInterim('')
    setVoice('listening')
    const h = listen(sRef.current.lang, { cloud, onInterim: setInterim, onLevel: setLevel })
    listenRef.current = h
    h.promise.then((res) => {
      if (my !== runId.current) return
      listenRef.current = null
      setVoice('idle')
      if (res.unsupported) { set({ fallback: true }); return }
      handleRef.current(res.text || '')
    })
  }, [cloud])

  const stopListening = () => { runId.current++; listenRef.current?.stop(); listenRef.current = null; setVoice('idle') }

  const ask = useCallback(async (text) => { await say(text); startListening() }, [say, startListening])

  // ------------------------------------------------------------ prompts per phase
  const promptFor = (st) => {
    const L = st.lang
    if (st.phase === 'intent') return t('welcome', L)
    if (st.phase === 'confirmScheme') return t('confirmScheme', L, F(st).name[L])
    if (st.phase === 'elig') return F(st).elig[st.eligIdx].q[L]
    if (st.phase === 'offerOldAge') return t('offerOldAge', L)
    if (st.phase === 'consent') return t('consent', L)
    if (st.phase === 'field') {
      const f = F(st).fields[st.fieldIdx]
      return st.sub === 'confirm' ? t('youSaid', L, spoken(f.type, st.pending.value, L)) : f.q[L]
    }
    if (st.phase === 'docs') return t('docsIntro', L, F(st).docs.map((d) => d.label[L]).join(', '))
    if (st.phase === 'review') return reviewText(st) + ' ' + t('reviewAsk', L)
    return ''
  }

  const reviewText = (st) => {
    const L = st.lang
    return t('reviewIntro', L) + ' ' + F(st).fields.map((f) => `${f.label[L]}: ${spoken(f.type, st.data[f.id]?.value, L)}.`).join(' ')
  }

  const go = (patch, preface) => {
    const next = { ...sRef.current, failures: 0, ...patch }
    setS(next)
    sRef.current = next
    const p = promptFor(next)
    return ask(preface ? `${preface} ${p}` : p)
  }

  const nextField = (st, data) => {
    if (st.fromReview) return go({ data, phase: 'review', sub: 'ask', pending: null, fromReview: false, failures: 0, fallback: false })
    if (st.fieldIdx + 1 < F(st).fields.length) {
      return go({ data, fieldIdx: st.fieldIdx + 1, sub: 'ask', pending: null, failures: 0, fallback: false })
    }
    return go({ data, phase: 'docs', sub: 'ask', pending: null, failures: 0, fallback: false })
  }

  // ------------------------------------------------------------ the brain
  const handleAnswer = async (text, typed = false) => {
    const st = sRef.current
    const L = st.lang
    const cfg = cfgRef.current
    const field = st.phase === 'field' ? F(st).fields[st.fieldIdx] : null
    if (typed && (st.phase === 'intent' || st.phase === 'field')) track('typed', { field: field?.id })
    if (!text.trim()) {
      const failures = st.failures + 1
      const typeable = st.phase === 'intent' || (st.phase === 'field' && st.sub === 'ask')
      set({ failures, fallback: st.fallback || (typeable && failures >= 2) })
      sRef.current = { ...sRef.current, failures }
      // After two silent tries, stop listening automatically and let her tap the mic or the buttons.
      if (failures >= 2) return say(`${t('notHeard', L)} ${t('fallbackOffer', L)}`)
      return ask(t('notHeard', L))
    }
    setLog((g) => [...g.slice(-30), { who: 'user', text }])
    setVoice('thinking')
    const step = st.phase === 'intent' ? 'intent' : (st.phase === 'field' && st.sub === 'ask') ? 'field' : 'yesno'
    let res
    try {
      res = await api('/api/understand', { step, text, lang: L, field_id: field?.id })
    } catch {
      setVoice('idle')
      return ask(t('notHeard', L))
    }
    setVoice('idle')

    if (res.command === 'repeat') return ask(promptFor(st))
    if (res.command === 'back') return goBack(st)
    if (res.command === 'help' && st.phase === 'field') {
      track('help', { field: field.id })
      return ask(`${field.help?.[L] || ''} ${field.example[L]}. ${field.q[L]}`)
    }

    switch (st.phase) {
      case 'intent': {
        if (!res.scheme) return ask(t('intentUnknown', L))
        const sch = cfg.schemes[res.scheme]
        if (!sch.available) return ask(t('comingSoon', L, sch.name[L]))
        return go({ phase: 'confirmScheme', scheme: res.scheme })
      }
      case 'confirmScheme':
        if (res.answer === true) { track('scheme'); return go({ phase: 'elig', eligIdx: 0 }, t('eligIntro', L)) }
        if (res.answer === false) return go({ phase: 'intent', scheme: null })
        return ask(t('sayYesNo', L))
      case 'elig': {
        if (res.answer === null) return ask(t('sayYesNo', L))
        const q = F(st).elig[st.eligIdx]
        if (res.answer === false) {
          track('ineligible', { detail: q.id })
          // Not a widow (or under the bar)? Many such applicants are 60+: offer the old-age pension instead.
          if (st.scheme === 'widow_pension') {
            return go({ phase: 'offerOldAge' }, q.fail[L])
          }
          set({ phase: 'ineligible' })
          return say(`${q.fail[L]} ${t('eligFail', L)}`)
        }
        if (st.eligIdx + 1 < F(st).elig.length) return go({ eligIdx: st.eligIdx + 1 })
        track('eligible')
        return go({ phase: 'consent' })
      }
      case 'offerOldAge':
        if (res.answer === true) { track('scheme'); return go({ phase: 'elig', scheme: 'old_age_pension', eligIdx: 0 }, t('eligIntro', L)) }
        if (res.answer === false) { set({ phase: 'ineligible' }); return say(t('eligFail', L)) }
        return ask(t('sayYesNo', L))
      case 'consent':
        if (res.answer === true) return go({ phase: 'field', fieldIdx: 0, sub: 'ask', consent: true }, t('firstField', L))
        if (res.answer === false) { set({ phase: 'ineligible' }); return say(t('consentNo', L)) }
        return ask(t('sayYesNo', L))
      case 'field': {
        if (st.sub === 'confirm') {
          if (res.answer === true) {
            track('field_ok', { field: field.id })
            const data = { ...st.data, [field.id]: st.pending }
            return nextField(st, data)
          }
          if (res.answer === false && res.correction) {
            // "No, it is sixty two": take the new answer straight away.
            set({ sub: 'ask', pending: null })
            sRef.current = { ...sRef.current, sub: 'ask', pending: null }
            return handleAnswer(text, typed)
          }
          if (res.answer === false) return go({ sub: 'ask', pending: null }, t('askAgain', L))
          // Neither yes nor no: treat it as a corrected answer.
          set({ sub: 'ask' })
          sRef.current = { ...sRef.current, sub: 'ask' }
          return handleAnswer(text, typed)
        }
        const f = res.field
        if (!f.error && field.type === 'age' && Number(f.value) < F(st).minAge) f.error = 'below_min_age'
        if (f.error) {
          track('field_error', { field: field.id, detail: f.error })
          const failures = st.failures + 1
          const fb = failures >= 2
          set({ failures, fallback: fb || st.fallback })
          return ask(`${t(`errors.${f.error}`, L) || t('notHeard', L)}${fb ? ' ' + t('fallbackOffer', L) : ''}`)
        }
        return go({ sub: 'confirm', pending: { value: f.value, value_en: f.value_en } })
      }
      case 'docs':
        if (res.answer === true || /aage|आगे|next|ముందుకు|skip|बाद/i.test(text)) return go({ phase: 'review' })
        return ask(promptFor(st))
      case 'review': {
        if (res.answer === true) return submit()
        const lower = text.toLowerCase()
        const hit = FIELD_WORDS.find(([, words]) => words.some((w) => lower.includes(w)))
        if (hit) return editField(hit[0])
        return ask(t('reviewAsk', L))
      }
      default:
        return null
    }
  }

  handleRef.current = handleAnswer

  const goBack = (st) => {
    if (st.phase === 'field' && st.sub === 'confirm') return go({ sub: 'ask', pending: null })
    if (st.phase === 'field' && st.fieldIdx > 0) return go({ fieldIdx: st.fieldIdx - 1, sub: 'ask', pending: null, failures: 0 })
    if (st.phase === 'field') return go({ phase: 'consent' })
    if (st.phase === 'consent') return go({ phase: 'elig', eligIdx: F(st).elig.length - 1 })
    if (st.phase === 'elig' && st.eligIdx > 0) return go({ eligIdx: st.eligIdx - 1 })
    if (st.phase === 'elig' || st.phase === 'confirmScheme' || st.phase === 'offerOldAge') return go({ phase: 'intent', scheme: null })
    if (st.phase === 'docs') return go({ phase: 'field', fieldIdx: F(st).fields.length - 1, sub: 'ask' })
    if (st.phase === 'review') return go({ phase: 'docs' })
    return ask(promptFor(st))
  }

  const editField = (id) => {
    stopListening(); stopSpeaking()
    const idx = F(sRef.current).fields.findIndex((f) => f.id === id)
    return go({ phase: 'field', fieldIdx: idx, sub: 'ask', pending: null, fromReview: true, failures: 0, fallback: false })
  }

  const submit = async () => {
    const st = sRef.current
    const L = st.lang
    set({ phase: 'submitting' })
    setVoice('thinking')
    try {
      const { id } = await api('/api/applications', { lang: L, scheme: st.scheme, data: st.data, docs: st.docs, consent: !!st.consent })
      track('submitted', { ms: Date.now() - startedAt.current })
      set({ phase: 'done', appId: id, status: 'prepared' })
      setVoice('idle')
      await say(t('done', L, id.split('').join(' ').replace(/-/g, ', ')))
    } catch (e) {
      setVoice('idle')
      const bad = Object.keys(e.body?.errors || {})[0]
      if (bad === 'consent') return go({ phase: 'consent' })
      if (bad) return editField(bad)
      set({ phase: 'review' })
      return ask(t('notHeard', L))
    }
  }

  const checkStatus = async (id) => {
    const L = sRef.current.lang
    try {
      const r = await api(`/api/applications/${encodeURIComponent(id)}`)
      set({ status: r.status, appId: r.id })
      await say(t(`status.${r.status}`, L) + (r.reason ? ` ${t('reasonPrefix', L)}${r.reason}` : ''))
    } catch {
      await say(t('notHeard', L))
    }
  }

  // ------------------------------------------------------------ user actions
  const chooseLang = (l) => {
    session.current = Math.random().toString(36).slice(2) + Date.now().toString(36)
    startedAt.current = Date.now()
    const next = { ...sRef.current, lang: l, phase: 'intent', scheme: null }
    sRef.current = next
    track('start')
    setS(next); sRef.current = next
    ask(t('welcome', l))
  }

  const resume = () => {
    session.current = Math.random().toString(36).slice(2) + Date.now().toString(36)
    startedAt.current = Date.now()
    const next = { ...saved, pending: null, sub: 'ask' }
    setSaved(null); setS(next); sRef.current = next
    ask(promptFor(next))
  }

  const restart = () => {
    stopListening(); stopSpeaking()
    try { localStorage.removeItem(SAVE_KEY) } catch { /* ignore */ }
    setLog([])
    setS({ lang: null, phase: 'lang', scheme: null, eligIdx: 0, fieldIdx: 0, sub: 'ask', pending: null, data: {}, docs: {}, failures: 0, fallback: false, fromReview: false, appId: null, status: null })
  }

  const tapAnswer = (text) => { stopListening(); stopSpeaking(); handleAnswer(text, true) }
  const micTap = () => {
    if (voice === 'listening') { listenRef.current?.stop(); return }
    stopSpeaking()
    startListening()
  }

  const addDoc = (id, url) => {
    const docs = { ...sRef.current.docs, [id]: url }
    set({ docs })
    sRef.current = { ...sRef.current, docs }
    const all = F(sRef.current).docs.every((d) => docs[d.id])
    say(t('docTaken', lang)).then(() => (all ? go({ phase: 'review' }) : null))
  }

  // ------------------------------------------------------------ render
  if (!cfg) return <div className="splash"><Logo /></div>
  if (cfg.error) return <div className="splash"><Logo /><p>Server not reachable. Please try again.</p></div>

  if (s.phase === 'lang') {
    return (
      <div className="shell">
        <header className="top"><Logo /></header>
        <main className="lang-screen">
          <h1 className="hero">बोलिए, फ़ॉर्म हम भरेंगे<span>మాట్లాడండి, ఫారం మేం నింపుతాం · Speak, we fill the form</span></h1>
          <p className="hero-sub">For everyone who cannot read, see, hear or type: fill a government application by phone call, at the office kiosk, or here, and it goes straight to the officer's desk.</p>
          {saved && <button className="resume" onClick={resume}>↻ {t('ui.resume', saved.lang)}</button>}
          <div className="lang-grid">
            {LANGS.map((l) => (
              <button key={l.id} className="lang-tile" onClick={() => chooseLang(l.id)}>
                <span className="lang-native">{l.native}</span>
                <span className="lang-hello">{l.hello} 👋</span>
              </button>
            ))}
          </div>
          {!browserCanListen && !(cloud && canRecord) && <p className="warn">{t('ui.noMic', 'en')}</p>}
          <div className="try">
            <b>Try saying · बोलकर देखें · చెప్పి చూడండి</b>
            <span>English: “My husband passed away, I need a pension”</span>
            <span>हिंदी: “मेरे पति नहीं रहे, मुझे पेंशन चाहिए”</span>
            <span>తెలుగు: “నాకు వృద్ధాప్య పింఛను కావాలి”</span>
            <em>Use fake details. Allow the microphone when Chrome asks.</em>
          </div>
          <div className="channels">
            <a className="channel" href="/call">📞 <b>Call Saathi</b><span>Any basic phone · no app, no screen</span></a>
            <a className="channel" href="/kiosk">🎧 <b>Office kiosk</b><span>Screen + headphones at the office</span></a>
            <a className="channel" href="/operator">🏢 <b>Officer's desk</b><span>Applications waiting to be filed</span></a>
          </div>
          <TrackBox onCheck={(id, l) => { set({ lang: l, phase: 'track' }); sRef.current = { ...sRef.current, lang: l }; checkStatus(id) }} />
          <p className="engine">{cloud ? '🎙️ Sarvam AI voice' : '🎙️ Browser voice (demo mode)'} · {cfg.providers.openai ? 'AI understanding on' : 'offline understanding'}</p>
        </main>
        <footer className="foot">{t('ui.disclaimer', 'hi')} · {t('ui.disclaimer', 'en')}</footer>
      </div>
    )
  }

  const stepIdx = { intent: 0, confirmScheme: 0, elig: 1, offerOldAge: 1, consent: 1, ineligible: 1, field: 2, docs: 3, review: 4, submitting: 4, done: 5, track: 5 }[s.phase]
  const lastSaathi = [...log].reverse().find((m) => m.who === 'saathi')
  const yesNo = ['confirmScheme', 'elig', 'offerOldAge', 'consent', 'review'].includes(s.phase) || (s.phase === 'field' && s.sub === 'confirm')

  return (
    <div className="shell">
      <header className="top">
        <Logo small />
        <div className="top-actions">
          {lastSaathi && <button className="ghost" onClick={() => { stopListening(); say(lastSaathi.text) }}>🔊 {t('ui.repeat', lang)}</button>}
          <button className="ghost" onClick={restart}>↺ {t('ui.startOver', lang)}</button>
        </div>
      </header>
      <Progress steps={t('ui.steps', lang)} active={stepIdx} />
      <main className="stage">
        <section className="talk">
          <div className="bubble saathi" key={lastSaathi?.text}>{lastSaathi?.text}</div>
          {s.phase === 'intent' && <p className="hint">{t('welcomeHint', lang)}</p>}
          {s.phase === 'field' && s.sub === 'ask' && field && <p className="hint">{field.icon} {field.example[lang]}</p>}
          {s.phase === 'field' && s.sub === 'confirm' && field && (
            <div className="confirm-card">
              <span>{field.icon} {field.label[lang]}</span>
              <strong>{field.type === 'aadhaar' || field.type === 'account' ? spoken(field.type, s.pending.value, lang).replace(/ /g, '') : shown(field.type, s.pending.value, lang)}</strong>
              {s.pending.value_en && s.pending.value_en !== s.pending.value && <em>{s.pending.value_en}</em>}
            </div>
          )}

          {!['done', 'ineligible', 'submitting', 'track'].includes(s.phase) && (
            <MicButton state={voice} level={level} interim={interim} onTap={micTap} lang={lang} />
          )}

          {yesNo && voice !== 'thinking' && (
            <div className="yn">
              <button className="yes" onClick={() => tapAnswer(t('ui.yes', 'en'))}>✓ {t('ui.yes', lang)}</button>
              <button className="no" onClick={() => tapAnswer(t('ui.no', 'en'))}>✕ {t('ui.no', lang)}</button>
            </div>
          )}

          {s.phase === 'field' && s.sub === 'ask' && s.fallback && field && (
            ['phone', 'aadhaar', 'account', 'age'].includes(field.type)
              ? <Keypad onDone={(v) => tapAnswer(v)} label={t('ui.ok', lang)} />
              : <TextFallback onDone={(v) => tapAnswer(v)} label={t('ui.ok', lang)} placeholder={field.label[lang]} upper={field.type === 'ifsc'} />
          )}
          {s.phase === 'intent' && s.fallback && (
            <TextFallback onDone={(v) => tapAnswer(v)} label={t('ui.ok', lang)} placeholder={t('welcomeHint', lang)} />
          )}
          {((s.phase === 'field' && s.sub === 'ask') || s.phase === 'intent') && !s.fallback && (
            <button className="link" onClick={() => { stopListening(); set({ fallback: true }) }}>⌨ {t('ui.typeInstead', lang)}</button>
          )}

          {s.phase === 'docs' && (
            <Docs docs={flow.docs} have={s.docs} lang={lang} onAdd={addDoc} onNext={() => { stopListening(); go({ phase: 'review' }) }} />
          )}
          {s.phase === 'review' && (
            <button className="primary big" onClick={() => { stopListening(); stopSpeaking(); submit() }}>✓ {t('ui.submit', lang)}</button>
          )}
          {s.phase === 'submitting' && <div className="spinner" aria-label="loading" />}

          {s.phase === 'ineligible' && <button className="primary big" onClick={restart}>↺ {t('ui.startOver', lang)}</button>}

          {(s.phase === 'done' || s.phase === 'track') && s.appId && (
            <div className="done">
              {s.phase === 'done' && <div className="confetti" aria-hidden>🎉</div>}
              <p className="id-label">Tracking ID</p>
              <p className="track-id">{s.appId}</p>
              <span className={`status-pill ${s.status}`}>{t(`status.${s.status}`, lang)}</span>
              {s.phase === 'done' && <Handoff id={s.appId} lang={lang} />}
              <div className="done-actions">
                <a className="primary" href={`/api/applications/${s.appId}/pdf`} target="_blank" rel="noreferrer">📄 {t('ui.downloadPdf', lang)}</a>
                <button className="secondary" onClick={() => checkStatus(s.appId)}>🔔 {t('ui.checkStatus', lang)}</button>
                <a className="whatsapp" target="_blank" rel="noreferrer"
                  href={`https://wa.me/?text=${encodeURIComponent(t('shareText', lang, s.appId, `${window.location.origin}/?track=${s.appId}`))}`}>
                  💬 {t('ui.shareWhatsApp', lang)}
                </a>
              </div>
            </div>
          )}
          <p className="privacy">🔒 {t('ui.privacy', lang)}</p>
        </section>

        {['field', 'docs', 'review', 'submitting', 'done'].includes(s.phase) && (
          <FormCard
            fields={flow.fields} data={s.data} lang={lang}
            activeId={s.phase === 'field' ? field?.id : null}
            pending={s.phase === 'field' ? s.pending : null}
            onEdit={s.phase === 'review' ? editField : null}
            title={t('ui.yourForm', lang)}
          />
        )}
      </main>
      <footer className="foot">{t('ui.disclaimer', lang)}</footer>
    </div>
  )
}

function TrackBox({ onCheck }) {
  const fromLink = new URLSearchParams(window.location.search).get('track') || ''
  const [open, setOpen] = useState(!!fromLink)
  const [v, setV] = useState(fromLink)
  const norm = (x) => {
    const d = x.replace(/\D/g, '')
    return d.length === 8 ? `SS-${d.slice(0, 4)}-${d.slice(4)}` : x.trim().toUpperCase()
  }
  if (!open) return <button className="link" onClick={() => setOpen(true)}>🔎 {t('ui.trackPrompt', 'hi')} · {t('ui.trackPrompt', 'en')}</button>
  return (
    <form className="track" onSubmit={(e) => { e.preventDefault(); if (v) onCheck(norm(v), 'hi') }}>
      <input value={v} onChange={(e) => setV(e.target.value)} placeholder="SS-1234-5678" inputMode="text" aria-label="Tracking ID" />
      <button className="primary" type="submit">{t('ui.checkStatus', 'en')}</button>
    </form>
  )
}

// The bridge to the counter: the operator scans this and sees the whole form, already checked.
function Handoff({ id, lang }) {
  const [src, setSrc] = useState(null)
  const url = `${window.location.origin}/operator?id=${id}`
  useEffect(() => { QRCode.toDataURL(url, { margin: 1, width: 360 }).then(setSrc).catch(() => {}) }, [url])
  return (
    <div className="handoff">
      {src && <img src={src} alt="QR code for the MeeSeva operator" width="180" height="180" />}
      <div>
        <p className="handoff-title">🏢 {t('ui.nextStep', lang)}</p>
        <p className="handoff-sub">{t('ui.operatorScan', lang)} · {t('ui.noAgent', lang)}</p>
      </div>
    </div>
  )
}
