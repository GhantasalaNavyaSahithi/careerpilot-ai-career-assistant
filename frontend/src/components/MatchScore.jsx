/** Semicircle gauge. score is 0-100. */
export default function MatchScore({ score = 0 }) {
  const pct = Math.max(0, Math.min(100, score))
  const r = 36
  const arc = Math.PI * r
  const color = pct >= 70 ? 'var(--teal)' : pct >= 40 ? 'var(--amber)' : 'var(--muted)'
  return (
    <div className="score" aria-label={`${Math.round(pct)} percent match`}>
      <svg width="84" height="46" viewBox="0 0 84 46" aria-hidden="true">
        <path d="M6 42 A36 36 0 0 1 78 42" fill="none" stroke="var(--line)" strokeWidth="8" strokeLinecap="round" />
        <path d="M6 42 A36 36 0 0 1 78 42" fill="none" stroke={color} strokeWidth="8" strokeLinecap="round"
          strokeDasharray={`${(arc * pct) / 100} ${arc}`} />
      </svg>
      <div className="num">{Math.round(pct)}%</div>
      <div className="cap">match</div>
    </div>
  )
}
