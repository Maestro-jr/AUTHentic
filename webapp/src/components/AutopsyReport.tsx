import { useState } from "react";
import type { Autopsy } from "../lib/types";
import { ScammerScript } from "./ScammerScript";
import { downloadCardPng } from "../lib/shareCard";
import { reportScam } from "../lib/api";

const URGENCY_LABEL: Record<string, string> = {
  now: "Do now",
  if_exposed: "If you already responded",
  soon: "Soon",
};

export function AutopsyReport({ autopsy }: { autopsy: Autopsy }) {
  const [showSimple, setShowSimple] = useState(false);
  const [sharing, setSharing] = useState(false);
  const [reportState, setReportState] = useState<"idle" | "sending" | "done">("idle");
  const a = autopsy;
  const reportable = a.verdict !== "SAFE" && a.indicators.length > 0;

  const report = async () => {
    setReportState("sending");
    try {
      await reportScam(a.indicators, a.verdict);
      setReportState("done");
    } catch {
      setReportState("idle");
    }
  };

  const share = async () => {
    setSharing(true);
    try {
      await downloadCardPng(a);
    } catch {
      /* export is best-effort */
    } finally {
      setSharing(false);
    }
  };

  return (
    <div className="report">
      <div className="report__actions">
        {reportable && (
          <button
            className="btn btn--ghost"
            onClick={report}
            disabled={reportState !== "idle"}
            title="Add these indicators to the shared scam database"
          >
            {reportState === "done"
              ? "✓ Reported — thank you"
              : reportState === "sending"
                ? "Reporting…"
                : "🚩 Report to protect others"}
          </button>
        )}
        <button className="btn btn--ghost" onClick={share} disabled={sharing}>
          {sharing ? "Preparing…" : "📤 Share this autopsy"}
        </button>
      </div>

      {/* Quick "what is it" trio */}
      <div className="findings">
        <Finding label="Cause of death" value={a.cause_of_death} hint="What kind of attack this is" />
        {a.murder_weapon && (
          <Finding label="The murder weapon" value={a.murder_weapon} hint="How it does the damage" />
        )}
        {a.motive && <Finding label="The motive" value={a.motive} hint="What they actually want" />}
      </div>

      {a.explain_simple && (
        <section className="card card--simple">
          <button className="card__toggle" onClick={() => setShowSimple((s) => !s)}>
            🧓 Explain it to my mother {showSimple ? "▲" : "▼"}
          </button>
          {showSimple && <p className="card__simple-text">{a.explain_simple}</p>}
        </section>
      )}

      <ScammerScript steps={a.scammers_script} />

      {a.psychological_tricks.length > 0 && (
        <section className="card">
          <h3 className="card__title">
            <span className="card__title-icon">🧠</span> The psychological tricks
          </h3>
          <p className="card__lead">This is how it got past your guard:</p>
          <ul className="tricks">
            {a.psychological_tricks.map((t, i) => (
              <li key={i} className="trick">
                <span className="trick__name">{t.name}</span>
                <span className="trick__exp">{t.explanation}</span>
              </li>
            ))}
          </ul>
        </section>
      )}

      {a.time_of_death.length > 0 && (
        <section className="card">
          <h3 className="card__title">
            <span className="card__title-icon">⏱️</span> Time of death
          </h3>
          <p className="card__lead">What would have happened if you had gone along with it:</p>
          <ol className="steps">
            {a.time_of_death.map((s, i) => (
              <li key={i}>{s}</li>
            ))}
          </ol>
        </section>
      )}

      {a.antidote.length > 0 && (
        <section className="card card--antidote">
          <h3 className="card__title">
            <span className="card__title-icon">💊</span> The antidote
          </h3>
          <ul className="antidote">
            {a.antidote.map((step, i) => (
              <li key={i} className={`antidote__item antidote__item--${step.urgency}`}>
                <span className="antidote__tag">{URGENCY_LABEL[step.urgency] ?? step.urgency}</span>
                <span>{step.action}</span>
              </li>
            ))}
          </ul>
        </section>
      )}

      {a.indicators.length > 0 && (
        <section className="card">
          <h3 className="card__title">
            <span className="card__title-icon">🔎</span> Evidence found
          </h3>
          <ul className="indicators">
            {a.indicators.map((ind, i) => (
              <li key={i} className="indicator">
                <span className="indicator__type">{ind.type}</span>
                <code className="indicator__value">{ind.value}</code>
                {ind.note && <span className="indicator__note">{ind.note}</span>}
                {!!ind.reported_count && (
                  <span className="indicator__reports">reported {ind.reported_count}×</span>
                )}
              </li>
            ))}
          </ul>
        </section>
      )}

      {a.teach_back && (
        <section className="card card--teach">
          <h3 className="card__title">
            <span className="card__title-icon">🎓</span> Lock it in
          </h3>
          <p className="teach__q">{a.teach_back.question}</p>
          <details className="teach__a">
            <summary>Show the answer</summary>
            <p>{a.teach_back.answer}</p>
          </details>
        </section>
      )}

      <footer className="report__meta">
        Analyzed by <strong>{a.meta.model}</strong>
        {a.meta.mock && " (mock mode — set ANTHROPIC_API_KEY for live analysis)"} ·{" "}
        {a.meta.latency_ms} ms · schema v{a.meta.schema_version}
      </footer>
    </div>
  );
}

function Finding({ label, value, hint }: { label: string; value: string; hint: string }) {
  return (
    <div className="finding">
      <div className="finding__label">{label}</div>
      <div className="finding__value">{value}</div>
      <div className="finding__hint">{hint}</div>
    </div>
  );
}
