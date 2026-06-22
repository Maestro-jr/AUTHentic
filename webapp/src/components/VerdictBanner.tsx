import type { Verdict } from "../lib/types";

interface Props {
  verdict: Verdict;
  confidence: number;
  note?: string;
}

const COPY: Record<Verdict, { label: string; sub: string; icon: string }> = {
  SAFE: { label: "SAFE", sub: "No clear signs of a scam here.", icon: "✓" },
  SUSPICIOUS: { label: "SUSPICIOUS", sub: "Be careful — several warning signs.", icon: "!" },
  DANGER: { label: "DANGER", sub: "This is a scam. Do not act on it.", icon: "✕" },
};

export function VerdictBanner({ verdict, confidence, note }: Props) {
  const c = COPY[verdict];
  return (
    <section className={`verdict verdict--${verdict.toLowerCase()}`} role="status" aria-live="polite">
      <div className="verdict__icon" aria-hidden>
        {c.icon}
      </div>
      <div className="verdict__body">
        <div className="verdict__label">{c.label}</div>
        <div className="verdict__sub">{c.sub}</div>
      </div>
      <div className="verdict__confidence">
        <div className="verdict__confidence-num">{confidence}%</div>
        <div className="verdict__confidence-label">confidence</div>
        <div className="verdict__meter" aria-hidden>
          <span style={{ width: `${confidence}%` }} />
        </div>
      </div>
      {note && <p className="verdict__note">{note}</p>}
    </section>
  );
}
