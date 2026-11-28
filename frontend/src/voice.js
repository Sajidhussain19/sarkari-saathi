// Voice engine: Sarvam (Indian voices, server-side key) when configured,
// otherwise the browser's built-in speech. Every path fails safe to the next.
import { LANGS } from './i18n.js'

const speechCode = (lang) => LANGS.find((l) => l.id === lang)?.speech || 'hi-IN'
const SR = typeof window !== 'undefined' && (window.SpeechRecognition || window.webkitSpeechRecognition)

export const browserCanListen = !!SR
export const canRecord = typeof window !== 'undefined' && !!navigator.mediaDevices?.getUserMedia && typeof MediaRecorder !== 'undefined'

let currentAudio = null

export function stopSpeaking() {
  if (currentAudio) { currentAudio.pause(); currentAudio = null }
  if (window.speechSynthesis) window.speechSynthesis.cancel()
}

async function cloudSpeak(text, lang) {
  const r = await fetch('/api/tts', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ text, lang }) })
  if (!r.ok) throw new Error('tts unavailable')
  const { audio, mime } = await r.json()
  return new Promise((resolve) => {
    const a = new Audio(`data:${mime};base64,${audio}`)
    currentAudio = a
    a.onended = a.onerror = () => { currentAudio = null; resolve() }
    a.play().catch(() => resolve())
  })
}

function pickVoice(lang) {
  const code = speechCode(lang)
  const voices = window.speechSynthesis?.getVoices() || []
  return voices.find((v) => v.lang === code) || voices.find((v) => v.lang?.startsWith(lang)) || null
}

function browserSpeak(text, lang) {
  if (!window.speechSynthesis) return Promise.resolve()
  // Chrome stops long utterances; speak sentence by sentence.
  const parts = text.split(/(?<=[.?!।])\s+/).filter(Boolean)
  return parts.reduce((p, part) => p.then(() => new Promise((resolve) => {
    const u = new SpeechSynthesisUtterance(part)
    u.lang = speechCode(lang)
    const v = pickVoice(lang)
    if (v) u.voice = v
    u.rate = 0.92
    u.onend = u.onerror = () => resolve()
    window.speechSynthesis.speak(u)
    setTimeout(resolve, 2000 + part.length * 120) // safety net if onend never fires
  })), Promise.resolve())
}

export async function speak(text, lang, cloud) {
  stopSpeaking()
  if (cloud) {
    try { return await cloudSpeak(text, lang) } catch { /* fall through */ }
  }
  return browserSpeak(text, lang)
}

// ---------------------------------------------------------------- listening
// Generous timing for elderly and first-time users who pause while speaking.
export const TIMING = { waitForSpeech: 12000, silenceAfterSpeech: 2800, maxUtterance: 30000 }

function browserListen(lang, onInterim) {
  let rec
  let stopped = false
  let finish = () => {}
  const promise = new Promise((resolve) => {
    const started = Date.now()
    let lastSpeech = 0
    let finalText = ''
    let interimText = ''
    let done = false
    finish = () => {
      if (done) return
      done = true
      stopped = true
      clearInterval(timer)
      try { rec.stop() } catch { /* already stopped */ }
      resolve({ text: (finalText + ' ' + interimText).trim(), lang })
    }
    const begin = () => {
      rec = new SR()
      rec.lang = speechCode(lang)
      rec.interimResults = true
      rec.maxAlternatives = 1
      rec.continuous = true // keep listening through short pauses
      rec.onresult = (e) => {
        let interim = ''
        for (let i = e.resultIndex; i < e.results.length; i++) {
          const r = e.results[i]
          if (r.isFinal) finalText += (finalText ? ' ' : '') + r[0].transcript.trim()
          else interim += r[0].transcript
        }
        interimText = interim
        lastSpeech = Date.now()
        onInterim?.((finalText + ' ' + interimText).trim())
      }
      rec.onerror = (e) => { if (e.error === 'not-allowed' || e.error === 'service-not-allowed') finish() }
      // Chrome sometimes ends the session on its own (e.g. a long silence). Restart until our own timers decide.
      rec.onend = () => { if (!stopped) { try { begin() } catch { finish() } } }
      rec.start()
    }
    const timer = setInterval(() => {
      const now = Date.now()
      if (lastSpeech && now - lastSpeech > TIMING.silenceAfterSpeech) finish()
      else if (!lastSpeech && now - started > TIMING.waitForSpeech) finish()
      else if (now - started > TIMING.maxUtterance) finish()
    }, 200)
    try { begin() } catch { finish() }
  })
  // Tapping the mic while listening submits what was heard so far.
  return { promise, stop: () => finish() }
}

function cloudListen(lang, onInterim, onLevel) {
  let stopFn = () => {}
  const promise = (async () => {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true } })
    const rec = new MediaRecorder(stream)
    const chunks = []
    rec.ondataavailable = (e) => e.data.size && chunks.push(e.data)
    const ctx = new AudioContext()
    const an = ctx.createAnalyser()
    an.fftSize = 512
    ctx.createMediaStreamSource(stream).connect(an)
    const buf = new Uint8Array(an.fftSize)
    const started = Date.now()
    let lastVoice = 0
    let heard = false
    const done = new Promise((res) => { rec.onstop = res })
    rec.start(250)
    stopFn = () => rec.state === 'recording' && rec.stop()
    // Simple voice-activity detection using the same generous timing as the browser path.
    const tick = setInterval(() => {
      an.getByteTimeDomainData(buf)
      let sum = 0
      for (const v of buf) sum += (v - 128) ** 2
      const level = Math.sqrt(sum / buf.length) / 40
      onLevel?.(Math.min(1, level))
      const now = Date.now()
      if (level > 0.08) { lastVoice = now; heard = true }
      if ((heard && now - lastVoice > TIMING.silenceAfterSpeech) || now - started > TIMING.maxUtterance || (!heard && now - started > TIMING.waitForSpeech)) stopFn()
    }, 80)
    await done
    clearInterval(tick)
    stream.getTracks().forEach((t) => t.stop())
    ctx.close()
    onLevel?.(0)
    if (!heard) return { text: '', lang }
    onInterim?.('…')
    const fd = new FormData()
    fd.append('file', new Blob(chunks, { type: rec.mimeType || 'audio/webm' }), 'speech.webm')
    fd.append('lang', lang)
    const r = await fetch('/api/stt', { method: 'POST', body: fd })
    if (!r.ok) throw new Error('stt unavailable')
    const j = await r.json()
    onInterim?.(j.transcript)
    return { text: j.transcript || '', lang: j.lang || lang }
  })()
  return { promise, stop: () => stopFn() }
}

/** Start listening. Returns { promise -> {text, lang}, stop() }. */
export function listen(lang, { cloud, onInterim, onLevel } = {}) {
  if (cloud && canRecord) {
    const h = cloudListen(lang, onInterim, onLevel)
    // If the cloud path fails mid-way, fall back to the browser recogniser.
    const promise = h.promise.catch(() => (SR ? browserListen(lang, onInterim).promise : { text: '', lang }))
    return { promise, stop: h.stop }
  }
  if (SR) return browserListen(lang, onInterim)
  return { promise: Promise.resolve({ text: '', lang, unsupported: true }), stop: () => {} }
}
