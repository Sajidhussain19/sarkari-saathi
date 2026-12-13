// "Under the hood": what Saathi heard, what it understood, who decided (our rules, the AI, the keypad)
// and which checks passed. Shown on request, for mentors and judges.
export function Trace({ tr }) {
  if (!tr) return null
  const src = { rules: 'our rules', llm: 'AI (checked by our rules)', keypad: 'keypad', 'keypad + rules': 'keypad + our rules' }[tr.source] || tr.source
  return (
    <div className="trace">
      <div className="trace-row">
        <span className="trace-step">{tr.step}</span>
        <span>heard “{tr.heard}”</span>
        <span>→ <b>{tr.value_en && tr.value_en !== tr.value ? `${tr.value} (${tr.value_en})` : String(tr.value ?? '—')}</b></span>
        <span className="trace-src">{src}{tr.confidence !== undefined ? ` · confidence ${tr.confidence}` : ''} · {tr.ms} ms</span>
      </div>
      {tr.checks?.length > 0 && (
        <div className="trace-checks">
          {tr.checks.map((c) => <span key={c.check} className={c.ok ? 'ok' : 'bad'}>{c.ok ? '✓' : '✗'} {c.check}</span>)}
        </div>
      )}
    </div>
  )
}
