export default function SkillBadge({ name, variant = '', onRemove }) {
  return (
    <span className={`badge ${variant}`}>
      {name}
      {onRemove && (
        <button type="button" onClick={onRemove} aria-label={`Remove ${name}`}>×</button>
      )}
    </span>
  )
}
