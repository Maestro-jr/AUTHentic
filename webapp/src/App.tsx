import { useEffect, useState } from "react";
import { PasteBox, type SubmitOpts } from "./components/PasteBox";
import { VerdictBanner } from "./components/VerdictBanner";
import { AutopsyReport } from "./components/AutopsyReport";
import { getHealth, requestAutopsy, type Health } from "./lib/api";
import type { Autopsy } from "./lib/types";
import { loadSurvivor, recordVerdict, survivorBlurb, type SurvivorState } from "./lib/survivor";

export default function App() {
  const [autopsy, setAutopsy] = useState<Autopsy | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [health, setHealth] = useState<Health | null>(null);
  const [survivor, setSurvivor] = useState<SurvivorState>(() => loadSurvivor());

  useEffect(() => {
    getHealth().then(setHealth);
  }, []);

  const run = async (content: string, opts: SubmitOpts) => {
    setLoading(true);
    setError(null);
    setAutopsy(null);
    try {
      const result = await requestAutopsy({
        content,
        content_type: opts.contentType,
        language: opts.language,
        simple_mode: opts.simpleMode,
      });
      setAutopsy(result);
      setSurvivor(recordVerdict(result.verdict));
    } catch (e) {
      setError(e instanceof Error ? e.message : "Something went wrong. Is the backend running?");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app">
      <header className="app__header">
        <div className="brand">
          <span className="brand__mark">🔬</span>
          <div>
            <h1 className="brand__name">AUTHentic</h1>
            <p className="brand__tag">The Scam Autopsy Engine</p>
          </div>
        </div>
        <div className="app__header-right">
          {survivor.caught > 0 && (
            <span className="survivor" title={survivorBlurb(survivor)}>
              🛡️ {survivor.caught} spotted
            </span>
          )}
          {health && (
            <span className={`status status--${health.mode}`} title={`Model: ${health.model}`}>
              {health.mode === "live" ? "● live" : "● mock mode"}
            </span>
          )}
        </div>
      </header>

      <main className="app__main">
        <p className="lede">
          Paste a scam that almost got you. We&apos;ll show you exactly how it works, why it nearly
          worked — and make you harder to fool next time.
        </p>

        <PasteBox onSubmit={run} loading={loading} />

        {loading && (
          <div className="loading">
            <div className="loading__spinner" aria-hidden />
            <span>Performing the autopsy…</span>
          </div>
        )}

        {error && (
          <div className="error" role="alert">
            <strong>Couldn&apos;t complete the autopsy.</strong>
            <span>{error}</span>
            <small>If you&apos;re developing locally, start the backend: <code>uvicorn app.main:app --reload</code></small>
          </div>
        )}

        {autopsy && !loading && (
          <div className="result">
            <VerdictBanner
              verdict={autopsy.verdict}
              confidence={autopsy.confidence}
              note={autopsy.confidence_note}
            />
            <AutopsyReport autopsy={autopsy} />
            <p className="survivor-blurb">🛡️ {survivorBlurb(survivor)}</p>
          </div>
        )}
      </main>

      <footer className="app__footer">
        Built to teach, not just to filter. · AUTHentic
      </footer>
    </div>
  );
}
