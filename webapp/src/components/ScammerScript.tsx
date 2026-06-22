interface Props {
  steps: string[];
}

// The killer feature: the trap retold from the attacker's point of view, as a timeline.
export function ScammerScript({ steps }: Props) {
  if (!steps.length) return null;
  return (
    <section className="card card--script">
      <h3 className="card__title">
        <span className="card__title-icon">🎭</span> The Scammer&apos;s Script
      </h3>
      <p className="card__lead">Here is the exact playbook they were running on you:</p>
      <ol className="timeline">
        {steps.map((step, i) => (
          <li key={i} className="timeline__step">
            <span className="timeline__num">{i + 1}</span>
            <span className="timeline__text">{step}</span>
          </li>
        ))}
      </ol>
    </section>
  );
}
