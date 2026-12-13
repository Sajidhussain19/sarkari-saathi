import PhoneSim from './PhoneSim.jsx'
import Live from './Live.jsx'
import { Logo } from './components.jsx'

// One screen for the projector: the person's story, the phone she calls from,
// and her form filling in at the ration shop while she talks.
export default function Stage() {
  return (
    <div className="stage-page">
      <header className="stage-story">
        <Logo small />
        <div className="story-step s-before"><i>🧓</i><span><b>Lakshmamma, 68</b>Speaks Telugu · cannot read</span></div>
        <div className="story-step s-pain"><i>⏳</i><span><b>Today</b>A morning standing in the ration line</span></div>
        <div className="story-step s-after"><i>📞</i><span><b>With Saathi</b>One call · 4 answers · queue number + time</span></div>
      </header>
      <main className="stage-main">
        <section className="stage-phone">
          <p className="stage-label">📞 Her basic phone</p>
          <PhoneSim embedded />
        </section>
        <section className="stage-live">
          <p className="stage-label">🏪 The ration shop's screen, live</p>
          <Live embedded />
        </section>
      </main>
      <footer className="stage-foot">
        <span>One engine → 📞 Phone · 🎧 Kiosk · 📱 App</span>
        <span>తెలుగు · हिंदी · English</span>
        <span>Every number checked by our rules, read back for a yes</span>
        <span>🔒 Aadhaar never shown in full</span>
      </footer>
    </div>
  )
}
