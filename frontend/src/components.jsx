import { useState } from 'react'
import { shown, t } from './i18n.js'

export function Logo({ small }) {
  return (
    <div className={`logo ${small ? 'small' : ''}`}>
      <svg viewBox="0 0 48 48" aria-hidden="true">
        <rect x="2" y="4" width="44" height="34" rx="12" fill="var(--brand)" />
        <path d="M14 38 L12 46 L22 38 Z" fill="var(--brand)" />
        {[0, 1, 2, 3, 4].map((i) => (
          <rect key={i} x={13 + i * 5} y={21 - [4, 8, 11, 7, 3][i]} width="3" height={[4, 8, 11, 7, 3][i] * 2} rx="1.5" fill={i === 2 ? 'var(--accent)' : '#fff'} />
        ))}
      </svg>
      <div>
        <b>सरकारी साथी</b>
        {!small && <span>Sarkari Saathi</span>}
      </div>
    </div>
  )
}

export function Progress({ steps, active }) {
  return (
    <ol className="progress" aria-label="progress">
      {steps.map((label, i) => (
        <li key={label} className={i < active ? 'done' : i === active ? 'now' : ''}>
          <span className="dot">{i < active ? '✓' : i + 1}</span>
          <span className="plabel">{label}</span>
        </li>
      ))}
    </ol>
  )
}

export function MicButton({ state, level, interim, onTap, lang }) {
  const label = { idle: t('ui.tapToSpeak', lang), listening: t('ui.listening', lang), thinking: t('ui.thinking', lang), speaking: t('ui.speaking', lang) }[state]
  const scale = state === 'listening' ? 1 + level * 0.5 : 1
  return (
    <div className="mic-wrap">
      <button className={`mic ${state}`} onClick={onTap} aria-label={label} disabled={state === 'thinking'}>
        <span className="ring" style={{ transform: `scale(${scale})` }} />
        <span className="ring r2" />
        {state === 'speaking' ? (
          <span className="bars" aria-hidden>{[0, 1, 2, 3, 4].map((i) => <i key={i} style={{ animationDelay: `${i * 0.12}s` }} />)}</span>
        ) : state === 'thinking' ? (
          <span className="dots" aria-hidden><i /><i /><i /></span>
        ) : (
          <svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 15a3 3 0 0 0 3-3V6a3 3 0 1 0-6 0v6a3 3 0 0 0 3 3Zm5-3a5 5 0 0 1-10 0H5a7 7 0 0 0 6 6.92V21h2v-2.08A7 7 0 0 0 19 12h-2Z" /></svg>
        )}
      </button>
      <p className="mic-label">{label}</p>
      <p className={`interim ${interim ? 'show' : ''}`}>{interim || ' '}</p>
    </div>
  )
}

export function FormCard({ fields, data, lang, activeId, pending, onEdit, title }) {
  const filled = fields.filter((f) => data[f.id]?.value).length
  return (
    <aside className="form-card" aria-label={title}>
      <div className="form-head">
        <h2>📝 {title}</h2>
        <span className="count">{filled}/{fields.length}</span>
      </div>
      <div className="bar"><i style={{ width: `${(filled / fields.length) * 100}%` }} /></div>
      <ul>
        {fields.map((f) => {
          const v = data[f.id]?.value
          const isActive = f.id === activeId
          const pend = isActive && pending?.value
          const cls = v && !isActive ? 'filled' : isActive ? (pend ? 'pending' : 'active') : ''
          const Tag = onEdit ? 'button' : 'div'
          return (
            <li key={f.id} className={cls}>
              <Tag className="row" {...(onEdit ? { onClick: () => onEdit(f.id), type: 'button' } : {})}>
                <span className="ficon">{f.icon}</span>
                <span className="flabel">{f.label[lang]}</span>
                <span className="fval">
                  {pend ? shown(f.type, pending.value, lang) : v ? shown(f.type, v, lang) : isActive ? '…' : ''}
                </span>
                <span className="fstate">{v && !isActive ? '✓' : onEdit ? '✎' : ''}</span>
              </Tag>
            </li>
          )
        })}
      </ul>
    </aside>
  )
}

export function Keypad({ onDone, label }) {
  const [v, setV] = useState('')
  const keys = ['1', '2', '3', '4', '5', '6', '7', '8', '9', '⌫', '0', 'OK']
  const press = (k) => {
    if (k === '⌫') setV((x) => x.slice(0, -1))
    else if (k === 'OK') { if (v) onDone(v) }
    else setV((x) => (x.length < 18 ? x + k : x))
  }
  return (
    <div className="keypad">
      <output>{v.replace(/(.{4})/g, '$1 ').trim() || '—'}</output>
      <div className="keys">
        {keys.map((k) => (
          <button key={k} type="button" className={k === 'OK' ? 'ok' : ''} onClick={() => press(k)} aria-label={k === 'OK' ? label : k}>
            {k === 'OK' ? label : k}
          </button>
        ))}
      </div>
    </div>
  )
}

export function TextFallback({ onDone, label, placeholder, upper }) {
  const [v, setV] = useState('')
  return (
    <form className="text-fallback" onSubmit={(e) => { e.preventDefault(); if (v.trim()) onDone(v.trim()) }}>
      <input autoFocus value={v} placeholder={placeholder} onChange={(e) => setV(upper ? e.target.value.toUpperCase() : e.target.value)} />
      <button className="primary" type="submit">{label}</button>
    </form>
  )
}

async function compress(file) {
  const img = await createImageBitmap(file)
  const max = 1280
  const k = Math.min(1, max / Math.max(img.width, img.height))
  const c = document.createElement('canvas')
  c.width = Math.round(img.width * k)
  c.height = Math.round(img.height * k)
  c.getContext('2d').drawImage(img, 0, 0, c.width, c.height)
  return c.toDataURL('image/jpeg', 0.7)
}

export function Docs({ docs, have, lang, onAdd, onNext }) {
  return (
    <div className="docs">
      {docs.map((d) => (
        <label key={d.id} className={`doc ${have[d.id] ? 'got' : ''}`}>
          {have[d.id] ? <img src={have[d.id]} alt="" /> : <span className="dicon">{d.icon}</span>}
          <span className="dlabel">{d.label[lang]}</span>
          <span className="dbtn">{have[d.id] ? `✓ ${t('ui.retake', lang)}` : `📷 ${t('ui.takePhoto', lang)}`}</span>
          <input type="file" accept="image/*" capture="environment" hidden
            onChange={async (e) => { const f = e.target.files?.[0]; if (f) onAdd(d.id, await compress(f)); e.target.value = '' }} />
        </label>
      ))}
      <button className="secondary" onClick={onNext}>{t('ui.next', lang)} →</button>
    </div>
  )
}
